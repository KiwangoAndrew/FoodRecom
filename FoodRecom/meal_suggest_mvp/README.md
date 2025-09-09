# Meal Suggestion MVP (FastAPI)

A secure MVP API that suggests meals (breakfast/lunch/dinner) based on time, user preferences, and pantry contents.

## Features
- JWT Auth (register/login)
- Pantry management per user
- Suggestion engine (time-of-day + preferences + pantry)
- OWASP-aligned security measures:
  - A01 Broken Access Control: JWT auth on protected routes; user ownership checks.
  - A02 Cryptographic Failures: Passwords hashed with bcrypt; HTTPS expected; JWT with HS256 + short expiry.
  - A03 Injection: SQLAlchemy ORM; Pydantic validation; no string-built SQL.
  - A04 Insecure Design: Input validation, rate limiting, explicit allow-list CORS, secure headers, minimal permissions.
  - A05 Security Misconfiguration: Secure defaults, env-driven secrets, strict CORS, production guidance.
  - A06 Vulnerable/Outdated Components: Pinned dependencies in `requirements.txt`.
  - A07 Identification & Authentication Failures: Strong auth flow; password policy; lock-down protected endpoints.
  - A08 Software/Data Integrity Failures: No dynamic code loading; strict dependency pins; checksum-ready deployment.
  - A09 Security Logging & Monitoring Failures: Structured logging to file + console; auth & critical actions logged.
  - A10 SSRF: No outbound URL fetch in API; if added, use allow-lists and timeouts.

## Quick Start
1. **Create and edit env file**
   ```bash
   cp .env.example .env
   # Edit .env -> set SECRET_KEY and ALLOWED_ORIGINS
   ```

2. **Create virtualenv & install**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Run the API**
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

4. **Open docs**
   - Swagger: http://localhost:8000/docs
   - ReDoc:   http://localhost:8000/redoc

## Example Flow (with `httpie`)
```bash
http POST :8000/auth/register email=test@example.com password='StrongPass!1' diet_pref=no_dairy allergies:='["lactose"]'
http POST :8000/auth/login email=test@example.com password='StrongPass!1'
# copy access_token
http GET :8000/me "Authorization: Bearer <token>"

# Add pantry
http POST :8000/pantry name=eggs "Authorization: Bearer <token>"
http POST :8000/pantry name=rice "Authorization: Bearer <token>"
http POST :8000/pantry name=beans "Authorization: Bearer <token>"

# Get suggestions
http GET :8000/suggestions "Authorization: Bearer <token>"
```

## Notes
- **Use HTTPS in production** (TLS termination via a reverse proxy like Nginx/Caddy).
- Configure **ALLOWED_ORIGINS** for your web/mobile client.
- Rotate **SECRET_KEY** and tokens periodically.
- Replace SQLite with Postgres for production.
