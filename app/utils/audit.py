"""Audit trail logging helper."""

from __future__ import annotations

from typing import Any

from flask import has_request_context, request

from app.extensions import db
from app.models.system import ActivityLog


def record_activity(
    module: str,
    action: str,
    description: str,
    user_id: int | None = None,
    entity_type: str | None = None,
    entity_id: str | int | None = None,
    metadata: dict[str, Any] | None = None,
    commit: bool = False,
) -> ActivityLog:
    """Create and optionally commit an audit trail entry."""
    ip_address: str | None = None
    if has_request_context():
        forwarded_for = request.headers.get("X-Forwarded-For")
        ip_address = forwarded_for.split(",")[0].strip() if forwarded_for else request.remote_addr

    entry = ActivityLog(
        user_id=user_id,
        module=module,
        action=action,
        entity_type=entity_type,
        entity_id=str(entity_id) if entity_id is not None else None,
        description=description,
        metadata_json=metadata,
        ip_address=ip_address,
    )
    db.session.add(entry)
    if commit:
        db.session.commit()
    return entry
