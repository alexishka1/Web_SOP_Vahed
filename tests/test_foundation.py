"""Foundation tests for Application Factory, Config, Health, and 15 Blueprints."""

from __future__ import annotations

import pytest

from app.config import ProductionConfig, _resolve_database_uri
from app.constants import MODULE_REGISTRY


def test_app_factory_configuration(app):
    assert app.config["TESTING"] is True
    assert app.config["APP_NAME"] == "RUANG MITRA"
    assert app.config["APP_TIMEZONE"] == "Asia/Jakarta"
    assert app.config["APP_CURRENCY"] == "IDR"


def test_database_uri_normalization():
    assert _resolve_database_uri(None) == "sqlite:///ruang_mitra_dev.db"
    assert (
        _resolve_database_uri("postgres://user:pass@host:5432/db")
        == "postgresql+psycopg://user:pass@host:5432/db"
    )
    assert (
        _resolve_database_uri("postgresql://user:pass@host:5432/db")
        == "postgresql+psycopg://user:pass@host:5432/db"
    )
    assert (
        _resolve_database_uri("postgresql+psycopg://user:pass@host:5432/db")
        == "postgresql+psycopg://user:pass@host:5432/db"
    )


def test_production_secret_validation(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "dev-insecure-change-me-in-env")
    with pytest.raises(RuntimeError):
        ProductionConfig.validate_for_production()

    monkeypatch.setenv("SECRET_KEY", "super-strong-production-secret-key-2026")
    ProductionConfig.validate_for_production()


def test_root_redirects_to_dashboard(client):
    resp = client.get("/", follow_redirects=False)
    assert resp.status_code == 302
    assert "/dashboard/" in resp.headers["Location"]


def test_health_endpoint(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    payload = resp.get_json()
    assert payload["status"] == "ok"
    assert payload["app_name"] == "RUANG MITRA"
    assert payload["timezone"] == "Asia/Jakarta"
    assert payload["currency"] == "IDR"
    assert payload["database"]["healthy"] is True
    assert payload["database"]["dialect"] == "sqlite"
    assert payload["modules_registered"] == 15
    assert payload["roles_defined"] == 4
    assert payload["payment_entities_defined"] == 3


@pytest.mark.parametrize("module_def", MODULE_REGISTRY, ids=lambda m: m.key)
def test_all_15_module_blueprints_respond(client, module_def):
    url = f"{module_def.url_prefix}/"
    # /auth/ intentionally redirects to /auth/login
    follow = module_def.key == "auth"
    resp = client.get(url, follow_redirects=follow)
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "RUANG MITRA" in html
    assert "PT BUMI Resources Tbk" in html


def test_404_error_page_indonesian(client):
    resp = client.get("/halaman-tidak-ada-123")
    assert resp.status_code == 404
    assert "Halaman Tidak Ditemukan" in resp.get_data(as_text=True)


def test_favicon_and_405_error_page_indonesian(client):
    fav_resp = client.get("/favicon.ico")
    assert fav_resp.status_code == 200
    assert "svg" in fav_resp.content_type

    css_resp = client.get("/static/css/app.css")
    assert css_resp.status_code == 200
    assert "--rm-navy-primary" in css_resp.get_data(as_text=True)

    method_resp = client.get("/auth/logout")
    assert method_resp.status_code == 405
    assert "Metode Tidak Diizinkan" in method_resp.get_data(as_text=True)


def test_vercel_ephemeral_mode_and_wsgi_entrypoint(monkeypatch, tmp_path):
    import wsgi

    assert wsgi.app is not None

    monkeypatch.setenv("VERCEL", "1")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setattr("tempfile.gettempdir", lambda: str(tmp_path))

    from app import create_app

    vercel_app = create_app("development")
    vclient = vercel_app.test_client()
    health_resp = vclient.get("/health")
    assert health_resp.status_code == 200
    assert health_resp.get_json()["database"]["healthy"] is True

    dash_resp = vclient.get("/dashboard/")
    assert dash_resp.status_code == 200
    assert "RUANG MITRA" in dash_resp.get_data(as_text=True)
