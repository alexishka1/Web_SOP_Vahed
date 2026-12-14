"""Document Archive routes (Stage 1 blueprint skeleton)."""

from app.blueprints.archives import archives_bp
from app.blueprints.common import render_module_foundation


@archives_bp.route("/")
def index() -> str:
    """Display module foundation view."""
    return render_module_foundation("archives")
