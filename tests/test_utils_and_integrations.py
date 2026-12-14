"""Tests for IDR currency formatting, Asia/Jakarta timezone, and integration adapters."""

from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal

from app.integrations.documents import get_document_engine_capabilities
from app.integrations.email import (
    ImapTlsEmailProvider,
    OAuth2EmailProvider,
    get_email_provider,
)
from app.utils.currency_utils import format_idr
from app.utils.datetime_utils import format_date_id, format_datetime_id, to_jakarta


def test_format_idr():
    assert format_idr(0) == "Rp 0"
    assert format_idr(15_000_000) == "Rp 15.000.000"
    assert format_idr(Decimal("250000000.50"), decimal_places=2) == "Rp 250.000.000,50"
    assert format_idr(-500_000) == "-Rp 500.000"
    assert format_idr(1000, with_symbol=False) == "1.000"
    assert format_idr(None) == "-"


def test_asia_jakarta_datetime_formatting():
    utc_dt = datetime(2026, 12, 14, 10, 30, 0, tzinfo=timezone.utc)
    jakarta_dt = to_jakarta(utc_dt)
    assert jakarta_dt is not None
    assert jakarta_dt.hour == 17
    assert jakarta_dt.minute == 30
    assert format_datetime_id(utc_dt) == "14 Des 2026, 17:30 WIB"

    # Naive datetime (as returned by SQLite) is treated as UTC and converted to WIB
    naive_utc = datetime(2026, 8, 17, 1, 5, 0)
    assert format_datetime_id(naive_utc) == "17 Agu 2026, 08:05 WIB"
    assert format_date_id(naive_utc) == "17 Agustus 2026"


def test_document_engine_capabilities():
    caps = get_document_engine_capabilities()
    assert caps.excel_available is True
    assert caps.pdf_available is True
    assert caps.word_available is True


def test_email_provider_abstraction_factory():
    imap_provider = get_email_provider({"EMAIL_INTEGRATION_MODE": "imap_tls"})
    assert isinstance(imap_provider, ImapTlsEmailProvider)
    ok, msg = imap_provider.test_connection()
    assert ok is False
    assert "IMAP" in msg

    oauth_provider = get_email_provider(
        {"EMAIL_INTEGRATION_MODE": "oauth2", "EMAIL_OAUTH_ENABLED": True}
    )
    assert isinstance(oauth_provider, OAuth2EmailProvider)
    ok_oauth, msg_oauth = oauth_provider.test_connection()
    assert ok_oauth is False
    assert "OAuth 2.0" in msg_oauth
