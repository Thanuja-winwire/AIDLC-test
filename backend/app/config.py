"""Application settings read from environment variables."""
import os


class Settings:
    """Runtime settings, read from environment variables with local-dev defaults."""

    DATABASE_URL: str = os.environ.get("DATABASE_URL", "sqlite:///./lms.db")
    SECRET_KEY: str = os.environ.get("SECRET_KEY", "dev-secret-change-me")
    STORAGE_DIR: str = os.environ.get("STORAGE_DIR", "./storage")
    MAX_UPLOAD_BYTES: int = int(os.environ.get("MAX_UPLOAD_BYTES", 10 * 1024 * 1024))
    ACCESS_TOKEN_MINUTES: int = int(os.environ.get("ACCESS_TOKEN_MINUTES", "480"))
    ALGORITHM: str = "HS256"
    CORS_ORIGINS: list = [
        o.strip()
        for o in os.environ.get("CORS_ORIGINS", "http://localhost:5173").split(",")
        if o.strip()
    ]


settings = Settings()

# Module-level aliases so `config.STORAGE_DIR` style access keeps working.
DATABASE_URL = settings.DATABASE_URL
SECRET_KEY = settings.SECRET_KEY
STORAGE_DIR = settings.STORAGE_DIR
MAX_UPLOAD_BYTES = settings.MAX_UPLOAD_BYTES
