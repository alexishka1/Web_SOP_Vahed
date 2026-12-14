"""Core system endpoints."""

import os

from flask import Response, current_app, jsonify, redirect, render_template, send_from_directory, url_for

from app.blueprints.core import core_bp
from app.services.system_service import get_system_health


@core_bp.route("/")
def index() -> Response:
    """Redirect application root to Dashboard."""
    return redirect(url_for("dashboard.index"))


@core_bp.route("/favicon.ico")
def favicon() -> Response:
    """Serve SVG application icon to prevent browser 404 requests on /favicon.ico."""
    img_dir = os.path.join(current_app.static_folder or "", "img")
    return send_from_directory(img_dir, "favicon.svg", mimetype="image/svg+xml")


@core_bp.route("/health")
def health() -> tuple[Response, int]:
    """Return machine-readable health status including DB check."""
    payload = get_system_health()
    status_code = 200 if payload["database"]["healthy"] else 503
    return jsonify(payload), status_code


@core_bp.route("/design-system/")
def design_system() -> str:
    """Display interactive UI component showcase and design tokens."""
    return render_template(
        "design_system/showcase.html",
        active_module="design_system",
    )
