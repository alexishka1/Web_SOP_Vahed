"""Letter Management module Blueprint."""

from flask import Blueprint

letters_bp = Blueprint("letters", __name__, url_prefix="/letters")

from app.blueprints.letters import routes  # noqa: E402, F401
