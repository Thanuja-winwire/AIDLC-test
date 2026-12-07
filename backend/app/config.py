import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./lms.db")
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me")
STORAGE_DIR = os.getenv("STORAGE_DIR", "./storage")
MAX_UPLOAD_BYTES = int(os.getenv("MAX_UPLOAD_BYTES", str(10 * 1024 * 1024)))
