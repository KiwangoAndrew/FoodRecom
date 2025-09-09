from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    SESSION_SECRET_KEY: str
    RATE_LIMIT_WINDOW_SEC: int
    RATE_LIMIT_MAX_REQUESTS: int
    SECRET_KEY: str = Field(..., min_length=16)
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 45
    ALGORITHM: str = "HS256"
    ALLOWED_ORIGINS: str = "http://localhost:3000"
    DATABASE_URL: str = "sqlite:///./app.db"
    ENV: str = "development"
    LOG_FILE: str = "app.log"

    class Config:
        env_file = ".env"

settings = Settings()