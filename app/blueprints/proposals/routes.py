"""Proposal Management routes (Stage 1-3 foundation shell)."""

from flask import request

from app.blueprints.common import render_module_foundation
from app.blueprints.proposals import proposals_bp


@proposals_bp.route("/")
def index() -> str:
    """Display module foundation view."""
    # TODO(Stage 3+): Enforce @login_required and @role_required(...)
    return render_module_foundation("proposals")


@proposals_bp.route("/create")
def create() -> str:
    """Display proposal registration intake shell (direct / email manual preview)."""
    channel = request.args.get("channel", "direct")
    channel_label = "Input Email Manual" if channel == "email" else "Penyerahan Langsung (Fisik)"
    return render_module_foundation(
        "proposals",
        active_module_override="proposals_create",
        page_title_override="Tambah Proposal",
        page_subtitle_override=f"Jalur Penerimaan: {channel_label}",
    )
