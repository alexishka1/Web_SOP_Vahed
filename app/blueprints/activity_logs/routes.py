"""Activity Logs routes (Stage 1 blueprint skeleton)."""

from app.blueprints.activity_logs import activity_logs_bp
from app.blueprints.common import render_module_foundation


@activity_logs_bp.route("/")
def index() -> str:
    """Display module foundation view."""
    return render_module_foundation("activity_logs")
