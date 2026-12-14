"""Digital SOP module Blueprint."""

from flask import Blueprint

sop_bp = Blueprint("sop", __name__, url_prefix="/sop")

from app.blueprints.sop import routes  # noqa: E402, F401
