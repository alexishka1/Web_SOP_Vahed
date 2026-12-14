"""Reporting routes (Stage 1 blueprint skeleton)."""

from app.blueprints.common import render_module_foundation
from app.blueprints.reports import reports_bp


@reports_bp.route("/")
def index() -> str:
    """Display module foundation view."""
    return render_module_foundation("reports")
