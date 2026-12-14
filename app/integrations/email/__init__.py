"""Email integration package (IMAP TLS and OAuth 2.0 abstractions)."""

from app.integrations.email.base import BaseEmailProvider, EmailMessageData, get_email_provider
from app.integrations.email.imap_client import ImapTlsEmailProvider
from app.integrations.email.oauth2_client import OAuth2EmailProvider

__all__ = [
    "BaseEmailProvider",
    "EmailMessageData",
    "ImapTlsEmailProvider",
    "OAuth2EmailProvider",
    "get_email_provider",
]
