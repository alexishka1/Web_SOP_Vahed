"""Pytest fixtures for RUANG MITRA application and database testing."""

from __future__ import annotations

import pytest

from app import create_app
from app.constants import SYSTEM_ROLES
from app.extensions import db
from app.models.auth import Role
from app.utils.decorators import role_required


@pytest.fixture()
def app():
    """Create a fresh Flask test application with isolated in-memory SQLite DB."""
    test_app = create_app(
        config_name="testing",
        config_overrides={
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
            "WTF_CSRF_ENABLED": True,
        },
    )

    @test_app.route("/_test/admin-only")
    @role_required("administrator")
    def _test_admin_only():
        return "ok-admin", 200

    with test_app.app_context():
        db.create_all()
        for role_data in SYSTEM_ROLES:
            db.session.add(
                Role(
                    code=role_data["code"],
                    name=role_data["name"],
                    description=role_data["description"],
                )
            )
        db.session.commit()
        yield test_app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    """Return Flask test client."""
    return app.test_client()
