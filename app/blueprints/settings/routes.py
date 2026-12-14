"""System Settings routes (Stage 1-3 foundation shell)."""

from app.blueprints.common import render_module_foundation
from app.blueprints.settings import settings_bp


@settings_bp.route("/")
def index() -> str:
    """Display module foundation view."""
    return render_module_foundation("settings")


@settings_bp.route("/master-data")
def master_data() -> str:
    """Display master data configuration shell (entities, categories, criteria)."""
    return render_module_foundation(
        "settings",
        active_module_override="master_data",
        page_title_override="Master Data",
        page_subtitle_override="Organisasi, Entitas Pembayaran (BUMI, KPC, Arutmin), Kategori & Kriteria",
    )
