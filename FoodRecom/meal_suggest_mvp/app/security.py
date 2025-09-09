from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
from starlette.requests import Request
from starlette.middleware.cors import CORSMiddleware
from fastapi import HTTPException, status
import time
from collections import defaultdict
from .config import settings

# Simple in-memory rate limiting: window + max requests per IP
RATE_LIMIT_WINDOW_SEC = 60
RATE_LIMIT_MAX_REQUESTS = 100
_requests = defaultdict(list)

class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host if request.client else "unknown"
        now = time.time()
        window = _requests[client_ip]
        # Remove old entries
        while window and now - window[0] > RATE_LIMIT_WINDOW_SEC:
            window.pop(0)
        if len(window) >= RATE_LIMIT_MAX_REQUESTS:
            return Response("Too Many Requests", status_code=429)
        window.append(now)
        response = await call_next(request)
        return response

class SecureHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response: Response = await call_next(request)
        # Security headers (API-friendly)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        # HSTS - only effective over HTTPS
        response.headers["Strict-Transport-Security"] = "max-age=63072000; includeSubDomains; preload"
        # Minimal CSP for API (blocks inline/external scripts if you ever serve HTML)
        response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'; base-uri 'none'"
        return response

def build_cors_middleware(app):
    origins = [o.strip() for o in settings.ALLOWED_ORIGINS.split(",") if o.strip()]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["GET","POST","DELETE","PUT","OPTIONS"],
        allow_headers=["Authorization","Content-Type"],
        max_age=86400,
    )
