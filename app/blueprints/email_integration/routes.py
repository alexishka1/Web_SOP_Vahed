"""Email Integration routes (Stage 1 blueprint skeleton)."""

from app.blueprints.common import render_module_foundation
from app.blueprints.email_integration import email_integration_bp


@email_integration_bp.route("/")
def index() -> str:
    """Display module foundation view."""
    return render_module_foundation("email_integration")
