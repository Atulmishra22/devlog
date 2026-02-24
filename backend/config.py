"""
DevLog – Application Configuration
====================================
Layered configuration system:
  BaseConfig  →  DevelopmentConfig
              →  TestingConfig
              →  ProductionConfig

Usage in app factory:
    app.config.from_object(get_config())
"""

import os
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Resolve the root directory of the project  (backend/)
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent

# Flask instance folder – holds the DB, uploads, and other runtime files.
# Kept *outside* the source tree so it is never accidentally committed.
INSTANCE_DIR = BASE_DIR / "instance"
INSTANCE_DIR.mkdir(exist_ok=True)   # create on first import, safe to call repeatedly

# Load .env *before* any class body executes so that os.getenv() calls
# inside class definitions and _require_env() see the correct values.
load_dotenv(BASE_DIR / ".env", override=False)


# ---------------------------------------------------------------------------
# Helper – read an env-var or raise a clear error in production
# ---------------------------------------------------------------------------
def _require_env(key: str, fallback: str | None = None) -> str:
    value = os.getenv(key, fallback)
    if value is None:
        raise RuntimeError(
            f"Required environment variable '{key}' is not set. "
            "Check your .env file or deployment secrets."
        )
    return value


# ===========================================================================
# Base – shared defaults for every environment
# ===========================================================================
class BaseConfig:
    # ── Core ────────────────────────────────────────────────────────────────
    SECRET_KEY: str = os.getenv("SECRET_KEY", "change-me-before-production-!!!")
    APP_NAME: str = "DevLog"
    APP_VERSION: str = "1.0.0"

    # ── SQLAlchemy ──────────────────────────────────────────────────────────
    SQLALCHEMY_TRACK_MODIFICATIONS: bool = False
    SQLALCHEMY_ECHO: bool = False                     # Raw SQL to stdout
    SQLALCHEMY_ENGINE_OPTIONS: dict = {
        "pool_pre_ping": True,                        # Recycle stale connections
        "pool_recycle": 300,                          # Seconds
    }

    # ── Flask-Security-Too ──────────────────────────────────────────────────
    SECURITY_PASSWORD_SALT: str = os.getenv(
        "SECURITY_PASSWORD_SALT", "devlog-salt-change-me"
    )
    # pbkdf2_sha512: recommended by Flask-Security-Too for production.
    # Unlike bcrypt it has no 72-byte input limit, so it handles the
    # HMAC-SHA512 pepper digest (128 bytes) that Flask-Security applies
    # before hashing without truncation or errors.
    SECURITY_PASSWORD_HASH: str = "pbkdf2_sha512"
    SECURITY_PASSWORD_LENGTH_MIN: int = 8

    # Token-based auth (SPA mode) -------------------------------------------
    SECURITY_TOKEN_AUTHENTICATION_HEADER: str = "Authorization"
    SECURITY_TOKEN_MAX_AGE: int = int(
        timedelta(hours=24).total_seconds()
    )                                                 # 86 400 s

    # Disable session / cookie mechanisms – we use Bearer tokens only -------
    SECURITY_LOGIN_URL: str = "/api/auth/login"
    SECURITY_LOGOUT_URL: str = "/api/auth/logout"
    SECURITY_REGISTER_URL: str = "/api/auth/register"

    # Disable redirects (headless/SPA)
    WTF_CSRF_ENABLED: bool = False
    SECURITY_REDIRECT_BEHAVIOR: str = "spa"
    SECURITY_CSRF_PROTECT_MECHANISMS: list = []       # JWT replaces CSRF
    SECURITY_RETURN_GENERIC_RESPONSES: bool = True    # Don't leak user existence

    # ── Flask-Mail (optional, for password-reset emails) ───────────────────
    MAIL_SERVER: str = os.getenv("MAIL_SERVER", "localhost")
    MAIL_PORT: int = int(os.getenv("MAIL_PORT", 587))
    MAIL_USE_TLS: bool = os.getenv("MAIL_USE_TLS", "true").lower() == "true"
    MAIL_USERNAME: str | None = os.getenv("MAIL_USERNAME")
    MAIL_PASSWORD: str | None = os.getenv("MAIL_PASSWORD")
    MAIL_DEFAULT_SENDER: str = os.getenv("MAIL_DEFAULT_SENDER", "noreply@devlog.app")
    SECURITY_EMAIL_SENDER: str = MAIL_DEFAULT_SENDER

    # ── Pagination ──────────────────────────────────────────────────────────
    PROJECTS_PER_PAGE: int = 12
    LOGS_PER_PAGE: int = 20
    COMMENTS_PER_PAGE: int = 10

    # ── CORS ────────────────────────────────────────────────────────────────
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    CORS_SUPPORTS_CREDENTIALS: bool = True

    # ── Upload limits ───────────────────────────────────────────────────────
    MAX_CONTENT_LENGTH: int = 5 * 1024 * 1024         # 5 MB


# ===========================================================================
# Development
# ===========================================================================
class DevelopmentConfig(BaseConfig):
    ENV: str = "development"
    DEBUG: bool = True
    TESTING: bool = False

    SQLALCHEMY_DATABASE_URI: str = os.getenv(
        "DEV_DATABASE_URL",
        f"sqlite:///{INSTANCE_DIR / 'devlog_dev.db'}",
    )
    SQLALCHEMY_ECHO: bool = True                      # Log every SQL statement


# ===========================================================================
# Testing
# ===========================================================================
class TestingConfig(BaseConfig):
    ENV: str = "testing"
    DEBUG: bool = False
    TESTING: bool = True

    # In-memory SQLite – fast, isolated, discarded after each test run
    SQLALCHEMY_DATABASE_URI: str = "sqlite:///:memory:"

    # Disable security features that complicate unit tests
    SECURITY_HASHING_SCHEMES: list = ["plaintext"]
    SECURITY_DEPRECATED_PASSWORD_SCHEMES: list = []
    SECURITY_PASSWORD_HASH: str = "plaintext"
    WTF_CSRF_ENABLED: bool = False


# ===========================================================================
# Production
# ===========================================================================
class ProductionConfig(BaseConfig):
    ENV: str = "production"
    DEBUG: bool = False
    TESTING: bool = False

    # In prod, DATABASE_URL must be set (e.g. PostgreSQL)
    SQLALCHEMY_DATABASE_URI: str = _require_env(
        "DATABASE_URL",
        # Provide a fallback only during local "production-like" runs
        fallback=f"sqlite:///{INSTANCE_DIR / 'devlog_prod.db'}",
    )

    SECRET_KEY: str = _require_env(
        "SECRET_KEY",
        fallback=None,          # type: ignore[arg-type]  – force set in prod
    )

    SECURITY_PASSWORD_SALT: str = _require_env(
        "SECURITY_PASSWORD_SALT",
        fallback=None,          # type: ignore[arg-type]
    )

    # Tighten CORS in production
    CORS_ORIGINS: list[str] = os.getenv(
        "CORS_ORIGINS", "https://devlog.app"
    ).split(",")

    # Stronger pool settings for PostgreSQL
    SQLALCHEMY_ENGINE_OPTIONS: dict = {
        "pool_pre_ping": True,
        "pool_recycle": 300,
        "pool_size": 10,
        "max_overflow": 20,
    }


# ===========================================================================
# Config map & factory
# ===========================================================================
_CONFIG_MAP: dict[str, type[BaseConfig]] = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
    # Aliases
    "dev": DevelopmentConfig,
    "test": TestingConfig,
    "prod": ProductionConfig,
}


def get_config(env: str | None = None) -> type[BaseConfig]:
    """
    Return the appropriate config class.

    Resolution order:
      1. Explicit ``env`` argument
      2. ``FLASK_ENV`` environment variable
      3. Falls back to ``DevelopmentConfig``
    """
    resolved = (env or os.getenv("FLASK_ENV", "development")).lower()
    return _CONFIG_MAP.get(resolved, DevelopmentConfig)
