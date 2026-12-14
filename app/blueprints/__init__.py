"""Central Blueprint registration for RUANG MITRA."""

from __future__ import annotations

from flask import Flask


def register_blueprints(app: Flask) -> None:
    """Register core and all 15 domain module Blueprints."""
    from app.blueprints.activity_logs import activity_logs_bp
    from app.blueprints.approvals import approvals_bp
    from app.blueprints.archives import archives_bp
    from app.blueprints.auth import auth_bp
    from app.blueprints.core import core_bp
    from app.blueprints.dashboard import dashboard_bp
    from app.blueprints.email_integration import email_integration_bp
    from app.blueprints.evaluations import evaluations_bp
    from app.blueprints.letters import letters_bp
    from app.blueprints.notifications import notifications_bp
    from app.blueprints.payments import payments_bp
    from app.blueprints.proposals import proposals_bp
    from app.blueprints.reports import reports_bp
    from app.blueprints.settings import settings_bp
    from app.blueprints.sop import sop_bp
    from app.blueprints.users import users_bp

    for blueprint in (
        core_bp,
        auth_bp,
        dashboard_bp,
        proposals_bp,
        email_integration_bp,
        evaluations_bp,
        approvals_bp,
        letters_bp,
        payments_bp,
        archives_bp,
        reports_bp,
        sop_bp,
        notifications_bp,
        users_bp,
        activity_logs_bp,
        settings_bp,
    ):
        app.register_blueprint(blueprint)
