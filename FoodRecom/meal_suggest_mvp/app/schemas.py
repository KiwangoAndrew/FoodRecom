from pydantic import BaseModel, EmailStr, Field, constr, field_validator
from typing import List, Optional

class UserCreate(BaseModel):
    username: str
    password: constr(min_length=8, max_length=128)
    diet_pref: str = Field(default="none", pattern=r"^(none|no_dairy|vegetarian|vegan|keto|halal)$")
    allergies: List[constr(strip_whitespace=True, min_length=1, max_length=40)] = []

class UserLogin(BaseModel):
    username: str
    password: constr(min_length=8, max_length=128)

class UserOut(BaseModel):
    id: int
    username: str
    diet_pref: str
    allergies: List[str]

    class Config:
        from_attributes = True

class PantryIn(BaseModel):
    name: constr(strip_whitespace=True, min_length=1, max_length=40, pattern=r"^[a-zA-Z0-9 _\-]+$")

class PantryOut(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class SuggestionOut(BaseModel):
    name: str
    meal_type: str
    ingredients: List[str]
    missing_ingredients: List[str]
    score: int

class FeedbackIn(BaseModel):
    meal_name: constr(strip_whitespace=True, min_length=1, max_length=80)
    action: constr(pattern=r"^(cooked|skipped|favorited)$")
