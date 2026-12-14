"""Core routes Blueprint (root redirect and system health endpoint)."""

from flask import Blueprint

core_bp = Blueprint("core", __name__)

from app.blueprints.core import routes  # noqa: E402, F401
