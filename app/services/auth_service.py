"""Authentication service helpers (foundation for Stage 2 full Auth module)."""

from __future__ import annotations

from app.extensions import db
from app.models.auth import User
from app.utils.audit import record_activity
from app.utils.datetime_utils import utc_now


def authenticate_user(username_or_email: str, raw_password: str) -> tuple[User | None, str | None]:
    """Verify credentials against database users and record audit events."""
    identifier = username_or_email.strip()
    if not identifier or not raw_password:
        return None, "Nama pengguna dan kata sandi wajib diisi."

    user = db.session.scalar(
        db.select(User).where(
            (User.username == identifier) | (User.email == identifier.lower())
        )
    )
    if user is None or not user.check_password(raw_password):
        record_activity(
            module="auth",
            action="login_failed",
            description=f"Percobaan masuk gagal untuk akun '{identifier}'.",
            commit=True,
        )
        return None, "Nama pengguna/email atau kata sandi tidak valid."

    if not user.is_active:
        record_activity(
            module="auth",
            action="login_blocked_inactive",
            user_id=user.id,
            entity_type="User",
            entity_id=user.id,
            description=f"Percobaan masuk akun nonaktif '{user.username}'.",
            commit=True,
        )
        return None, "Akun Anda berstatus nonaktif. Hubungi Administrator."

    user.last_login_at = utc_now()
    record_activity(
        module="auth",
        action="login_success",
        user_id=user.id,
        entity_type="User",
        entity_id=user.id,
        description=f"Pengguna '{user.username}' berhasil masuk.",
        commit=True,
    )
    return user, None
