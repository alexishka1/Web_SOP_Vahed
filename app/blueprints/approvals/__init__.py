"""Approval Management module Blueprint."""

from flask import Blueprint

approvals_bp = Blueprint("approvals", __name__, url_prefix="/approvals")

from app.blueprints.approvals import routes  # noqa: E402, F401
