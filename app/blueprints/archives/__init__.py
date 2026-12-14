"""Document Archive module Blueprint."""

from flask import Blueprint

archives_bp = Blueprint("archives", __name__, url_prefix="/archives")

from app.blueprints.archives import routes  # noqa: E402, F401
