"""Environment-aware configuration classes for RUANG MITRA."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _env_bool(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _env_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    return int(raw.strip())


def _resolve_database_uri(raw_url: str | None) -> str:
    """Normalize DATABASE_URL for SQLite local dev, Vercel /tmp demo, and PostgreSQL."""
    if not raw_url or not raw_url.strip():
        if os.getenv("VERCEL"):
            tmp_db = Path(tempfile.gettempdir()) / "ruang_mitra_demo.db"
            return f"sqlite:///{tmp_db.as_posix()}"
        return "sqlite:///ruang_mitra_dev.db"

    url = raw_url.strip()
    if url.startswith("postgres://"):
        return "postgresql+psycopg://" + url[len("postgres://") :]
    if url.startswith("postgresql://"):
        return "postgresql+psycopg://" + url[len("postgresql://") :]
    return url


def _resolve_upload_folder(raw_path: str | None) -> str:
    if os.getenv("VERCEL") and (not raw_path or not raw_path.strip()):
        return str(Path(tempfile.gettempdir()) / "ruang_mitra_uploads")
    path_str = (raw_path or "storage/uploads").strip()
    path = Path(path_str)
    if os.getenv("VERCEL") and not path.is_absolute():
        return str(Path(tempfile.gettempdir()) / path_str)
    if not path.is_absolute():
        path = BASE_DIR / path
    return str(path)


class BaseConfig:
    """Base configuration shared across environments."""

    APP_NAME = os.getenv("APP_NAME", "RUANG MITRA")
    APP_SUBTITLE = "Sponsorship & Donation Management System"
    ORGANIZATION_NAME = "PT BUMI Resources Tbk"
    DIVISION_NAME = "Divisi Corporate Strategy and President Director Office"
    APP_VERSION = "0.1.0-foundation"

    APP_TIMEZONE = os.getenv("APP_TIMEZONE", "Asia/Jakarta")
    APP_CURRENCY = os.getenv("APP_CURRENCY", "IDR")

    SECRET_KEY = os.getenv("SECRET_KEY", "dev-insecure-change-me-in-env")

    SQLALCHEMY_DATABASE_URI = _resolve_database_uri(os.getenv("DATABASE_URL"))
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
    }

    MAX_CONTENT_LENGTH = _env_int("MAX_CONTENT_LENGTH_MB", 10) * 1024 * 1024
    UPLOAD_FOLDER = _resolve_upload_folder(os.getenv("UPLOAD_FOLDER"))
    ALLOWED_UPLOAD_EXTENSIONS = {"pdf", "png", "jpg", "jpeg", "doc", "docx", "xls", "xlsx"}

    WTF_CSRF_ENABLED = _env_bool("WTF_CSRF_ENABLED", True)
    SESSION_COOKIE_HTTPONLY = _env_bool("SESSION_COOKIE_HTTPONLY", True)
    SESSION_COOKIE_SECURE = _env_bool("SESSION_COOKIE_SECURE", False)
    SESSION_COOKIE_SAMESITE = os.getenv("SESSION_COOKIE_SAMESITE", "Lax")

    # Email Integration (IMAP TLS + OAuth 2.0 abstraction)
    EMAIL_INTEGRATION_MODE = os.getenv("EMAIL_INTEGRATION_MODE", "imap_tls")
    EMAIL_IMAP_HOST = os.getenv("EMAIL_IMAP_HOST", "")
    EMAIL_IMAP_PORT = _env_int("EMAIL_IMAP_PORT", 993)
    EMAIL_IMAP_USE_TLS = _env_bool("EMAIL_IMAP_USE_TLS", True)
    EMAIL_IMAP_USERNAME = os.getenv("EMAIL_IMAP_USERNAME", "")
    EMAIL_IMAP_PASSWORD = os.getenv("EMAIL_IMAP_PASSWORD", "")
    EMAIL_PROPOSAL_FOLDER = os.getenv("EMAIL_PROPOSAL_FOLDER", "INBOX/Proposal")

    EMAIL_OAUTH_ENABLED = _env_bool("EMAIL_OAUTH_ENABLED", False)
    EMAIL_OAUTH_PROVIDER = os.getenv("EMAIL_OAUTH_PROVIDER", "microsoft")
    EMAIL_OAUTH_CLIENT_ID = os.getenv("EMAIL_OAUTH_CLIENT_ID", "")
    EMAIL_OAUTH_TENANT_ID = os.getenv("EMAIL_OAUTH_TENANT_ID", "")
    EMAIL_OAUTH_CLIENT_SECRET = os.getenv("EMAIL_OAUTH_CLIENT_SECRET", "")


class DevelopmentConfig(BaseConfig):
    """Local development configuration."""

    DEBUG = True
    ENV_NAME = "development"


class TestingConfig(BaseConfig):
    """Automated test configuration using isolated in-memory SQLite."""

    TESTING = True
    DEBUG = False
    ENV_NAME = "testing"
    SECRET_KEY = "test-secret-key-for-ruang-mitra-suite"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = True
    SESSION_COOKIE_SECURE = False


class ProductionConfig(BaseConfig):
    """Production configuration template with stricter security defaults."""

    DEBUG = False
    ENV_NAME = "production"
    SESSION_COOKIE_SECURE = _env_bool("SESSION_COOKIE_SECURE", True)

    @classmethod
    def validate_for_production(cls) -> None:
        """Ensure production deployments configure explicit strong secrets."""
        insecure_defaults = {
            "",
            "dev-insecure-change-me-in-env",
            "ganti-dengan-secret-key-acak-yang-kuat-minimal-32-karakter",
        }
        secret = os.getenv("SECRET_KEY", "").strip()
        if secret in insecure_defaults or len(secret) < 16:
            raise RuntimeError(
                "SECRET_KEY wajib diatur melalui environment variable pada mode production."
            )


CONFIG_MAP: dict[str, type[BaseConfig]] = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
