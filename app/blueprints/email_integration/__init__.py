"""Email Integration module Blueprint."""

from flask import Blueprint

email_integration_bp = Blueprint(
    "email_integration", __name__, url_prefix="/email-integration"
)

from app.blueprints.email_integration import routes  # noqa: E402, F401
