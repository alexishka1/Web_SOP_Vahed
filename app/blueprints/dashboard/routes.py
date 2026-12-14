"""Dashboard routes (Stage 1 system foundation overview)."""

from flask import render_template

from app.blueprints.dashboard import dashboard_bp
from app.integrations.documents import get_document_engine_capabilities
from app.services.system_service import get_system_health


@dashboard_bp.route("/")
def index() -> str:
    """Display foundation architecture summary and module readiness dashboard."""
    # TODO(Stage 2): Aktifkan @login_required setelah modul Authentication & User Seeding selesai.
    health = get_system_health()
    doc_caps = get_document_engine_capabilities()
    return render_template(
        "dashboard/index.html",
        active_module="dashboard",
        health=health,
        doc_caps=doc_caps,
        sample_budget_idr=250_000_000,
    )
