"""Application configuration with production safety checks.

`load_config(env)` is pure so it can be tested. The module-level constants keep
the names used by the rest of the app (SECRET_KEY, DATABASE_URL, ...).
"""
import os

DEV_SECRET = "dev-only-secret-change-me-in-production-0123456789"
DEFAULT_CORS = "http://localhost:5173,http://127.0.0.1:5173"
MIN_PROD_SECRET_LENGTH = 32


class ConfigError(RuntimeError):
    """Raised at startup when the configuration is unsafe or invalid."""


def _parse_origins(raw: str) -> list[str]:
    return [o.strip() for o in raw.split(",") if o.strip()]


def load_config(env) -> dict:
    app_env = (env.get("APP_ENV") or "development").strip().lower()
    secret = env.get("SECRET_KEY")
    database_url = env.get("DATABASE_URL") or "sqlite:///./decision_journal.db"
    origins = _parse_origins(env.get("CORS_ORIGINS") or DEFAULT_CORS)

    raw_expire = env.get("TOKEN_EXPIRE_MINUTES", "720")
    try:
        expire = int(str(raw_expire).strip())
    except ValueError:
        raise ConfigError(f"TOKEN_EXPIRE_MINUTES must be an integer, got {raw_expire!r}")
    if expire <= 0:
        raise ConfigError("TOKEN_EXPIRE_MINUTES must be a positive number of minutes")

    if app_env == "production":
        if not secret:
            raise ConfigError("SECRET_KEY must be set when APP_ENV=production")
        if secret == DEV_SECRET:
            raise ConfigError("SECRET_KEY must not be the development default when APP_ENV=production")
        if len(secret) < MIN_PROD_SECRET_LENGTH:
            raise ConfigError(
                f"SECRET_KEY must be at least {MIN_PROD_SECRET_LENGTH} characters when APP_ENV=production"
            )
        if "*" in origins:
            raise ConfigError("CORS_ORIGINS must not contain '*' when APP_ENV=production")
    elif not secret:
        secret = DEV_SECRET

    return {
        "APP_ENV": app_env,
        "SECRET_KEY": secret,
        "DATABASE_URL": database_url,
        "TOKEN_EXPIRE_MINUTES": expire,
        "CORS_ORIGINS": origins,
    }


_cfg = load_config(os.environ)
APP_ENV = _cfg["APP_ENV"]
SECRET_KEY = _cfg["SECRET_KEY"]
DATABASE_URL = _cfg["DATABASE_URL"]
TOKEN_EXPIRE_MINUTES = _cfg["TOKEN_EXPIRE_MINUTES"]
CORS_ORIGINS = _cfg["CORS_ORIGINS"]
