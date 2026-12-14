"""Proposal Evaluation module Blueprint."""

from flask import Blueprint

evaluations_bp = Blueprint("evaluations", __name__, url_prefix="/evaluations")

from app.blueprints.evaluations import routes  # noqa: E402, F401
