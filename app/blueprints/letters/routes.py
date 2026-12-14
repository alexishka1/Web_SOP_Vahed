"""Letter Management routes (Stage 1 blueprint skeleton)."""

from app.blueprints.common import render_module_foundation
from app.blueprints.letters import letters_bp


@letters_bp.route("/")
def index() -> str:
    """Display module foundation view."""
    return render_module_foundation("letters")
