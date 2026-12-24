import pytest

from app.config import DEV_SECRET, ConfigError, load_config

GOOD = "x" * 40


def test_development_defaults():
    cfg = load_config({})
    assert cfg["APP_ENV"] == "development"
    assert cfg["SECRET_KEY"] == DEV_SECRET
    assert cfg["TOKEN_EXPIRE_MINUTES"] == 720
    assert "http://localhost:5173" in cfg["CORS_ORIGINS"]


def test_production_requires_secret():
    with pytest.raises(ConfigError):
        load_config({"APP_ENV": "production"})


def test_production_rejects_dev_default_and_short_secret():
    with pytest.raises(ConfigError):
        load_config({"APP_ENV": "production", "SECRET_KEY": DEV_SECRET})
    with pytest.raises(ConfigError):
        load_config({"APP_ENV": "production", "SECRET_KEY": "short"})


def test_production_rejects_wildcard_cors():
    with pytest.raises(ConfigError):
        load_config({"APP_ENV": "production", "SECRET_KEY": GOOD, "CORS_ORIGINS": "https://a.com, *"})


def test_production_valid():
    cfg = load_config({"APP_ENV": "Production", "SECRET_KEY": GOOD, "CORS_ORIGINS": " https://a.com ,, https://b.com "})
    assert cfg["CORS_ORIGINS"] == ["https://a.com", "https://b.com"]


def test_token_expiry_parsing():
    assert load_config({"TOKEN_EXPIRE_MINUTES": " 30 "})["TOKEN_EXPIRE_MINUTES"] == 30
    for bad in ("abc", "0", "-5"):
        with pytest.raises(ConfigError):
            load_config({"TOKEN_EXPIRE_MINUTES": bad})
