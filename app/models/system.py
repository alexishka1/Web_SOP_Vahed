"""System configuration and audit trail models."""

from __future__ import annotations

import json
from datetime import datetime
from typing import Any, Optional

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions import db
from app.models.base import TimestampMixin
from app.utils.datetime_utils import utc_now


class SystemSetting(TimestampMixin, db.Model):
    """Stores configurable prototype parameters and system settings."""

    __tablename__ = "system_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    setting_key: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    setting_value: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    value_type: Mapped[str] = mapped_column(String(20), default="string", nullable=False)
    category: Mapped[str] = mapped_column(String(50), default="general", nullable=False, index=True)
    label: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_prototype_config: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_editable: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    def get_typed_value(self) -> Any:
        """Parse setting_value according to value_type."""
        if self.setting_value is None:
            return None
        if self.value_type == "int":
            return int(self.setting_value)
        if self.value_type == "float":
            return float(self.setting_value)
        if self.value_type == "bool":
            return self.setting_value.strip().lower() in {"1", "true", "yes", "on"}
        if self.value_type == "json":
            return json.loads(self.setting_value)
        return self.setting_value

    def __repr__(self) -> str:
        return f"<SystemSetting {self.setting_key}={self.setting_value}>"


class ActivityLog(db.Model):
    """Immutable audit trail recording sensitive and workflow actions."""

    __tablename__ = "activity_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    module: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    action: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    entity_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    entity_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    metadata_json: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    ip_address: Mapped[Optional[str]] = mapped_column(String(45), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False, index=True
    )

    user = relationship("User", lazy="joined")

    def __repr__(self) -> str:
        return f"<ActivityLog {self.module}.{self.action} ({self.created_at})>"
