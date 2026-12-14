"""Approval Management routes (Stage 1 blueprint skeleton)."""

from app.blueprints.approvals import approvals_bp
from app.blueprints.common import render_module_foundation


@approvals_bp.route("/")
def index() -> str:
    """Display module foundation view."""
    return render_module_foundation("approvals")
