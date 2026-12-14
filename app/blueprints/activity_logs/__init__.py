"""Activity Logs module Blueprint."""

from flask import Blueprint

activity_logs_bp = Blueprint("activity_logs", __name__, url_prefix="/activity-logs")

from app.blueprints.activity_logs import routes  # noqa: E402, F401
