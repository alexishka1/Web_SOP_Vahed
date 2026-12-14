"""System diagnostics and prototype configuration services."""

from __future__ import annotations

from typing import Any

from flask import current_app
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.constants import MODULE_REGISTRY, PAYMENT_ENTITIES, SYSTEM_ROLES
from app.extensions import db
from app.models.system import SystemSetting
from app.utils.datetime_utils import format_datetime_id, jakarta_now


def check_database_health() -> tuple[bool, str, str]:
    """Verify database connectivity and detect active SQLAlchemy dialect."""
    dialect = db.engine.dialect.name
    try:
        db.session.execute(text("SELECT 1"))
        return True, dialect, "Terhubung"
    except SQLAlchemyError as exc:
        return False, dialect, f"Gagal terhubung ({exc.__class__.__name__})"


def get_system_health() -> dict[str, Any]:
    """Build structured system status summary for /health and foundation overview."""
    db_ok, db_dialect, db_message = check_database_health()
    return {
        "status": "ok" if db_ok else "degraded",
        "app_name": current_app.config.get("APP_NAME", "RUANG MITRA"),
        "version": current_app.config.get("APP_VERSION", "0.1.0-foundation"),
        "environment": current_app.config.get("ENV_NAME", "unknown"),
        "timezone": current_app.config.get("APP_TIMEZONE", "Asia/Jakarta"),
        "currency": current_app.config.get("APP_CURRENCY", "IDR"),
        "server_time_wib": format_datetime_id(jakarta_now(), include_seconds=True),
        "database": {
            "healthy": db_ok,
            "dialect": db_dialect,
            "message": db_message,
        },
        "modules_registered": len(MODULE_REGISTRY),
        "roles_defined": len(SYSTEM_ROLES),
        "payment_entities_defined": len(PAYMENT_ENTITIES),
    }


def get_setting_value(key: str, default: Any = None) -> Any:
    """Retrieve typed configuration value from system_settings if present."""
    setting = db.session.scalar(db.select(SystemSetting).where(SystemSetting.setting_key == key))
    if setting is None:
        return default
    return setting.get_typed_value()
