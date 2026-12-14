"""Base abstraction and factory for email ingestion providers."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from flask import current_app


@dataclass(frozen=True)
class EmailAttachmentData:
    """Normalized email attachment payload."""

    filename: str
    content_type: str
    size_bytes: int
    payload: bytes = field(repr=False)


@dataclass(frozen=True)
class EmailMessageData:
    """Normalized email metadata extracted from corporate proposal folder."""

    message_uid: str
    sender_name: str
    sender_email: str
    subject: str
    received_at: datetime
    body_preview: str
    attachments: tuple[EmailAttachmentData, ...] = ()


class BaseEmailProvider(ABC):
    """Abstract interface allowing seamless switch between IMAP TLS and OAuth 2.0."""

    @abstractmethod
    def test_connection(self) -> tuple[bool, str]:
        """Verify connection and authentication against the configured mailbox."""

    @abstractmethod
    def fetch_proposal_messages(self, folder: str, limit: int = 20) -> list[EmailMessageData]:
        """Read unseen or recent proposal emails from the designated folder."""


def get_email_provider(config: dict[str, Any] | None = None) -> BaseEmailProvider:
    """Instantiate configured email provider without exposing transport details to services."""
    from app.integrations.email.imap_client import ImapTlsEmailProvider
    from app.integrations.email.oauth2_client import OAuth2EmailProvider

    cfg = config or current_app.config
    mode = str(cfg.get("EMAIL_INTEGRATION_MODE", "imap_tls")).lower()
    if mode == "oauth2" or cfg.get("EMAIL_OAUTH_ENABLED"):
        return OAuth2EmailProvider(
            provider=str(cfg.get("EMAIL_OAUTH_PROVIDER", "microsoft")),
            client_id=str(cfg.get("EMAIL_OAUTH_CLIENT_ID", "")),
            tenant_id=str(cfg.get("EMAIL_OAUTH_TENANT_ID", "")),
            client_secret=str(cfg.get("EMAIL_OAUTH_CLIENT_SECRET", "")),
        )
    return ImapTlsEmailProvider(
        host=str(cfg.get("EMAIL_IMAP_HOST", "")),
        port=int(cfg.get("EMAIL_IMAP_PORT", 993)),
        username=str(cfg.get("EMAIL_IMAP_USERNAME", "")),
        password=str(cfg.get("EMAIL_IMAP_PASSWORD", "")),
        use_tls=bool(cfg.get("EMAIL_IMAP_USE_TLS", True)),
    )
