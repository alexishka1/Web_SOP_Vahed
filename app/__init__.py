"""Flask Application Factory for RUANG MITRA."""

from __future__ import annotations

import importlib
import os
import tempfile
from pathlib import Path
from typing import Any

import click
from dotenv import load_dotenv
from flask import Flask, render_template
from flask_login import current_user
from flask_wtf.csrf import CSRFError

from app.blueprints import register_blueprints
from app.config import CONFIG_MAP, ProductionConfig
from app.constants import (
    MODULE_REGISTRY,
    PAYMENT_ENTITIES,
    PROPOSAL_STATUSES,
    PROPOSAL_STATUS_STYLES,
    SYSTEM_ROLES,
    get_sidebar_menu_for_role,
)
from app.extensions import csrf, db, login_manager, migrate
from app.utils.currency_utils import format_idr
from app.utils.datetime_utils import format_date_id, format_datetime_id


def create_app(
    config_name: str | None = None,
    config_overrides: dict[str, Any] | None = None,
) -> Flask:
    """Create and configure a Flask application instance."""
    load_dotenv(override=False)

    env_name = (
        config_name
        or os.getenv("APP_ENV")
        or os.getenv("FLASK_ENV")
        or "development"
    ).strip().lower()
    config_class = CONFIG_MAP.get(env_name, CONFIG_MAP["development"])

    is_vercel = bool(os.getenv("VERCEL"))
    flask_kwargs: dict[str, Any] = {
        "static_folder": "../public/static",
        "static_url_path": "/static",
    }
    if is_vercel:
        flask_kwargs["instance_path"] = str(Path(tempfile.gettempdir()) / "ruang_mitra_instance")
    else:
        flask_kwargs["instance_relative_config"] = True

    app = Flask(__name__, **flask_kwargs)
    app.config.from_object(config_class)
    if is_vercel and not os.getenv("DATABASE_URL") and not (
        config_overrides and "SQLALCHEMY_DATABASE_URI" in config_overrides
    ):
        tmp_db = Path(tempfile.gettempdir()) / "ruang_mitra_demo.db"
        app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{tmp_db.as_posix()}"
    if is_vercel and not (config_overrides and "UPLOAD_FOLDER" in config_overrides):
        app.config["UPLOAD_FOLDER"] = str(Path(tempfile.gettempdir()) / "ruang_mitra_uploads")
    if config_overrides:
        app.config.update(config_overrides)

    if env_name == "production":
        ProductionConfig.validate_for_production()

    os.makedirs(app.instance_path, exist_ok=True)
    if app.config.get("UPLOAD_FOLDER"):
        os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    _register_extensions(app)
    _register_user_loader()
    _register_template_helpers(app)
    _register_error_handlers(app)
    _register_cli_commands(app)
    register_blueprints(app)

    if is_vercel and app.config.get("SQLALCHEMY_DATABASE_URI", "").startswith("sqlite:///"):
        _bootstrap_ephemeral_vercel_demo(app)

    return app


def _bootstrap_ephemeral_vercel_demo(flask_app: Flask) -> None:
    """Create schema and seed ephemeral /tmp SQLite on Vercel cold start when no external DB is attached."""
    from app.seeders import seed_database

    with flask_app.app_context():
        db.create_all()
        seed_database(reset=False)


def _register_extensions(flask_app: Flask) -> None:
    db.init_app(flask_app)
    # Ensure all models are imported before Alembic/Flask-Migrate inspects metadata.
    importlib.import_module("app.models")

    migrate.init_app(flask_app, db)
    login_manager.init_app(flask_app)
    csrf.init_app(flask_app)


def _register_user_loader() -> None:
    from app.models.auth import User

    @login_manager.user_loader
    def load_user(user_id: str) -> User | None:
        if not user_id or not user_id.isdigit():
            return None
        return db.session.get(User, int(user_id))


def _register_template_helpers(app: Flask) -> None:
    app.jinja_env.filters["idr"] = format_idr
    app.jinja_env.filters["datetime_id"] = format_datetime_id
    app.jinja_env.filters["date_id"] = format_date_id
    app.jinja_env.globals["status_styles"] = PROPOSAL_STATUS_STYLES

    @app.context_processor
    def inject_global_context() -> dict[str, Any]:
        active_role_code = (
            current_user.role_code
            if getattr(current_user, "is_authenticated", False)
            else None
        )
        return {
            "app_name": app.config.get("APP_NAME", "RUANG MITRA"),
            "app_subtitle": app.config.get("APP_SUBTITLE", "Sponsorship & Donation Management System"),
            "organization_name": app.config.get("ORGANIZATION_NAME", "PT BUMI Resources Tbk"),
            "division_name": app.config.get(
                "DIVISION_NAME", "Divisi Corporate Strategy and President Director Office"
            ),
            "app_version": app.config.get("APP_VERSION", "0.1.0-foundation"),
            "app_timezone": app.config.get("APP_TIMEZONE", "Asia/Jakarta"),
            "nav_modules": MODULE_REGISTRY,
            "sidebar_groups": get_sidebar_menu_for_role(active_role_code),
            "status_styles": PROPOSAL_STATUS_STYLES,
            "system_roles": SYSTEM_ROLES,
            "payment_entities": PAYMENT_ENTITIES,
            "proposal_statuses": PROPOSAL_STATUSES,
        }


def _register_error_handlers(app: Flask) -> None:
    @app.errorhandler(403)
    def forbidden_error(_error: Exception) -> tuple[str, int]:
        return (
            render_template(
                "errors/error.html",
                status_code=403,
                error_title="Akses Ditolak",
                error_message="Anda tidak memiliki hak akses untuk membuka halaman atau tindakan ini.",
            ),
            403,
        )

    @app.errorhandler(404)
    def not_found_error(_error: Exception) -> tuple[str, int]:
        return (
            render_template(
                "errors/error.html",
                status_code=404,
                error_title="Halaman Tidak Ditemukan",
                error_message="Alamat yang Anda tuju tidak tersedia atau telah dipindahkan.",
            ),
            404,
        )

    @app.errorhandler(405)
    def method_not_allowed_error(_error: Exception) -> tuple[str, int]:
        return (
            render_template(
                "errors/error.html",
                status_code=405,
                error_title="Metode Tidak Diizinkan",
                error_message="Metode permintaan HTTP tidak didukung untuk alamat ini.",
            ),
            405,
        )

    @app.errorhandler(500)
    def internal_server_error(_error: Exception) -> tuple[str, int]:
        db.session.rollback()
        return (
            render_template(
                "errors/error.html",
                status_code=500,
                error_title="Terjadi Kesalahan Sistem",
                error_message="Sistem mengalami kendala internal. Silakan coba kembali atau hubungi Administrator.",
            ),
            500,
        )

    @app.errorhandler(CSRFError)
    def handle_csrf_error(error: CSRFError) -> tuple[str, int]:
        return (
            render_template(
                "errors/error.html",
                status_code=400,
                error_title="Sesi Formulir Tidak Valid",
                error_message=(
                    f"Validasi keamanan CSRF gagal ({error.description}). "
                    "Silakan muat ulang halaman dan kirim ulang formulir."
                ),
            ),
            400,
        )


def _register_cli_commands(flask_app: Flask) -> None:
    @flask_app.cli.command("seed")
    @click.option(
        "--reset",
        is_flag=True,
        default=False,
        help="Kosongkan dan isi ulang seluruh data demo prototype.",
    )
    def seed_command(reset: bool) -> None:
        """Isi database dengan master data dan data dummy prototype."""
        from app.seeders import seed_database

        result = seed_database(reset=reset)
        if result.get("skipped"):
            click.echo(f"Seeder dilewati: {result['reason']}")
        else:
            click.echo(
                f"Seeder selesai: {result['users']} pengguna, "
                f"{result['organizations']} organisasi, "
                f"{result['proposals']} proposal "
                f"(SP={result['sp_count']}, DN={result['dn_count']}), "
                f"{result['payments']} administrasi pembayaran."
            )
