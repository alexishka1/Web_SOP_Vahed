"""User Management routes (Stage 1 blueprint skeleton)."""

from app.blueprints.common import render_module_foundation
from app.blueprints.users import users_bp


@users_bp.route("/")
def index() -> str:
    """Display module foundation view."""
    return render_module_foundation("users")
