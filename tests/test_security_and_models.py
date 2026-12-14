"""Security, Model, RBAC, CSRF, and Audit Trail foundation tests."""

from __future__ import annotations

import re

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from app.constants import (
    ROLE_ADMINISTRATOR,
    ROLE_STAFF_CORPORATE_STRATEGY,
)
from app.extensions import db
from app.models.auth import Role, User
from app.models.system import ActivityLog, SystemSetting


def _extract_csrf_token(html: str) -> str:
    match = re.search(r'name="csrf_token"[^>]*value="([^"]+)"', html)
    assert match is not None, "CSRF token input not found in HTML response"
    return match.group(1)


def _create_user(
    username: str,
    email: str,
    role_code: str,
    password: str = "RahasiaAman123!",
    is_active: bool = True,
) -> User:
    role = db.session.scalar(db.select(Role).where(Role.code == role_code))
    assert role is not None
    user = User(
        username=username,
        full_name=f"Pengguna {username}",
        email=email,
        role_id=role.id,
        department="Corporate Strategy",
        is_active=is_active,
    )
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return user


def test_password_hashing_and_validation(app):
    role = db.session.scalar(db.select(Role).where(Role.code == ROLE_ADMINISTRATOR))
    assert role is not None
    user = User(
        username="admin.test",
        full_name="Admin Test",
        email="admin.test@example.local",
        role_id=role.id,
    )
    with pytest.raises(ValueError):
        user.set_password("short")

    user.set_password("StrongPass2026!")
    assert user.password_hash != "StrongPass2026!"
    assert user.check_password("StrongPass2026!") is True
    assert user.check_password("WrongPass") is False


def test_csrf_protection_enforced_on_post(client):
    resp = client.post(
        "/auth/login",
        data={"username": "admin", "password": "StrongPass2026!"},
    )
    assert resp.status_code == 400
    assert "Validasi keamanan CSRF gagal" in resp.get_data(as_text=True)


def test_login_logout_and_audit_trail(app, client):
    _create_user("staff.satu", "staff.satu@example.local", ROLE_STAFF_CORPORATE_STRATEGY)

    login_page = client.get("/auth/login")
    assert login_page.status_code == 200
    token = _extract_csrf_token(login_page.get_data(as_text=True))

    # Wrong password -> stays on login page and records failed audit log
    bad_resp = client.post(
        "/auth/login",
        data={"csrf_token": token, "username": "staff.satu", "password": "SalahPassword123"},
        follow_redirects=True,
    )
    assert bad_resp.status_code == 200
    assert "tidak valid" in bad_resp.get_data(as_text=True)

    # Correct password -> redirects to dashboard and records success audit log
    good_resp = client.post(
        "/auth/login",
        data={"csrf_token": token, "username": "staff.satu", "password": "RahasiaAman123!"},
        follow_redirects=False,
    )
    assert good_resp.status_code == 302
    assert "/dashboard/" in good_resp.headers["Location"]

    logs = db.session.scalars(db.select(ActivityLog)).all()
    actions = {log.action for log in logs}
    assert "login_failed" in actions
    assert "login_success" in actions


def test_rbac_decorator_enforces_roles(app, client):
    # Unauthenticated request redirects to login
    unauth_resp = client.get("/_test/admin-only", follow_redirects=False)
    assert unauth_resp.status_code == 302
    assert "/auth/login" in unauth_resp.headers["Location"]

    # Login as Staff Corporate Strategy -> 403 Forbidden on Admin route
    _create_user("staff.rbac", "staff.rbac@example.local", ROLE_STAFF_CORPORATE_STRATEGY)
    _create_user("admin.rbac", "admin.rbac@example.local", ROLE_ADMINISTRATOR)

    token = _extract_csrf_token(client.get("/auth/login").get_data(as_text=True))
    client.post(
        "/auth/login",
        data={"csrf_token": token, "username": "staff.rbac", "password": "RahasiaAman123!"},
    )
    forbidden_resp = client.get("/_test/admin-only")
    assert forbidden_resp.status_code == 403
    assert "Akses Ditolak" in forbidden_resp.get_data(as_text=True)

    # Logout and login as Administrator -> 200 OK
    dash_html = client.get("/dashboard/").get_data(as_text=True)
    logout_token = _extract_csrf_token(dash_html)
    client.post("/auth/logout", data={"csrf_token": logout_token})

    login_token = _extract_csrf_token(client.get("/auth/login").get_data(as_text=True))
    client.post(
        "/auth/login",
        data={"csrf_token": login_token, "username": "admin.rbac", "password": "RahasiaAman123!"},
    )
    allowed_resp = client.get("/_test/admin-only")
    assert allowed_resp.status_code == 200
    assert allowed_resp.get_data(as_text=True) == "ok-admin"


def test_system_setting_typed_values(app):
    s_int = SystemSetting(
        setting_key="sla_verification_days",
        setting_value="3",
        value_type="int",
        category="sla",
        label="Batas Verifikasi (Hari)",
    )
    s_bool = SystemSetting(
        setting_key="email_auto_sync_enabled",
        setting_value="true",
        value_type="bool",
        category="email",
        label="Sinkronisasi Email Otomatis",
    )
    s_json = SystemSetting(
        setting_key="evaluation_weights",
        setting_value='{"relevansi": 40, "dampak": 60}',
        value_type="json",
        category="evaluation",
        label="Bobot Evaluasi Prototype",
    )
    db.session.add_all([s_int, s_bool, s_json])
    db.session.commit()

    assert s_int.get_typed_value() == 3
    assert s_bool.get_typed_value() is True
    assert s_json.get_typed_value() == {"relevansi": 40, "dampak": 60}


def test_sqlite_foreign_keys_enforced(app):
    fk_status = db.session.execute(text("PRAGMA foreign_keys")).scalar()
    assert fk_status == 1

    user = _create_user("fk.tester", "fk.tester@example.local", ROLE_STAFF_CORPORATE_STRATEGY)
    role = db.session.get(Role, user.role_id)
    assert role is not None

    db.session.delete(role)
    with pytest.raises(IntegrityError):
        db.session.commit()
    db.session.rollback()
