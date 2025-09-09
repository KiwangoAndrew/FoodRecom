from fastapi import FastAPI, Request, Form, Depends, HTTPException, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from starlette.middleware.sessions import SessionMiddleware
from jose import jwt, JWTError
import secrets
import os

from . import models, database, security, recipes, auth, schemas
from .config import settings

app = FastAPI()

# 🔹 Security Middleware
app.add_middleware(security.RateLimitMiddleware)
app.add_middleware(security.SecureHeadersMiddleware)

# 🔹 Sessions (wraps JWT inside cookies) - Use secure session key
session_secret = os.getenv("SESSION_SECRET_KEY") or secrets.token_urlsafe(32)
app.add_middleware(SessionMiddleware, secret_key=session_secret, max_age=1800, same_site="lax", https_only=False)

# 🔹 CORS
security.build_cors_middleware(app)

# Static + Templates
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

models.Base.metadata.create_all(bind=database.engine)

# ======================================================
# 🔹 Helper functions
# ======================================================
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(request: Request, db: Session = Depends(get_db)):
    token = request.session.get("token")
    if not token:
        return None
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_data = payload.get("sub")
        if user_data is None or not isinstance(user_data, dict):
            return None
        email = user_data.get("email")
        if not email:
            return None
        return db.query(models.User).filter(models.User.email == email).first()
    except JWTError:
        return None

# ======================================================
# 🔹 Web Routes
# ======================================================

@app.get("/", response_class=HTMLResponse)
def home(request: Request, user=Depends(get_current_user)):
    return templates.TemplateResponse("index.html", {"request": request, "user": user})

@app.get("/register", response_class=HTMLResponse)
def register_form(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

@app.post("/register")
def register_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    # First check if user already exists
    existing_user = db.query(models.User).filter(models.User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Hash the password
    hashed_pw = auth.hash_password(user.password)
    
    # Create new user
    db_user = models.User(email=user.email, hashed_password=hashed_pw)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return RedirectResponse("/login", status_code=303)

@app.get("/login", response_class=HTMLResponse)
def login_form(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/login")
def login_user(request: Request, user: schemas.UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if not db_user or not auth.verify_password(user.password, db_user.hashed_password):
        raise HTTPException(status_code=400, detail="Invalid credentials")
    
    # Create access token
    token = auth.create_access_token({"email": db_user.email})
    
    # Set token in session
    request.session["token"] = token
    
    # Set up response with secure cookies
    response = RedirectResponse("/pantry", status_code=303)
    response.set_cookie("token", token, httponly=True, secure=False, samesite="lax", max_age=1800)
    
    return response

@app.get("/logout")
def logout(request: Request):
    # Clear session
    request.session.clear()
    
    # Create response and clear cookies
    response = RedirectResponse("/", status_code=303)
    response.delete_cookie("token")
    response.delete_cookie("session")
    response.delete_cookie("username")
    
    return response

@app.get("/pantry", response_class=HTMLResponse)
def pantry_page(request: Request, user=Depends(get_current_user), db: Session = Depends(get_db)):
    if not user:
        return RedirectResponse("/login", status_code=303)
    items = db.query(models.PantryItem).filter(models.PantryItem.owner_id == user.id).all()
    return templates.TemplateResponse("pantry.html", {"request": request, "user": user, "pantry": items})

@app.post("/pantry")
def add_pantry_item(request: Request, name: str = Form(...), user=Depends(get_current_user), db: Session = Depends(get_db)):
    if not user:
        return RedirectResponse("/login", status_code=303)
    
    # Validate input using Pydantic schema
    try:
        pantry_item = schemas.PantryIn(name=name)
        db.add(models.PantryItem(name=pantry_item.name, owner_id=user.id))
        db.commit()
    except Exception as e:
        raise HTTPException(status_code=400, detail="Invalid pantry item name")
    
    return RedirectResponse("/pantry", status_code=303)

@app.get("/suggestions", response_class=HTMLResponse)
def suggestions_page(request: Request, user=Depends(get_current_user), db: Session = Depends(get_db)):
    if not user:
        return RedirectResponse("/login", status_code=303)
    pantry = db.query(models.PantryItem).filter(models.PantryItem.owner_id == user.id).all()
    pantry_names = [i.name for i in pantry]
    meal = recipes.suggest_meal(pantry_names)
    return templates.TemplateResponse("suggestions.html", {"request": request, "user": user, "meal": meal})
