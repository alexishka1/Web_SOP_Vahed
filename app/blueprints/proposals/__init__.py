"""Proposal Management module Blueprint."""

from flask import Blueprint

proposals_bp = Blueprint("proposals", __name__, url_prefix="/proposals")

from app.blueprints.proposals import routes  # noqa: E402, F401
