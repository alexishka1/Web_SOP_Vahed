"""Proposal Evaluation routes (Stage 1 blueprint skeleton)."""

from app.blueprints.common import render_module_foundation
from app.blueprints.evaluations import evaluations_bp


@evaluations_bp.route("/")
def index() -> str:
    """Display module foundation view."""
    return render_module_foundation("evaluations")
