from pydantic_settings import BaseSettings
import os

class Settings(BaseSettings):
    APP_NAME: str = "AI Scout Maghreb"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./aiscout.db")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days

    class Config:
        env_file = ".env"

settings = Settings()
