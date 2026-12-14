"""OAuth 2.0 email integration abstraction placeholder."""

from __future__ import annotations

from app.integrations.email.base import BaseEmailProvider, EmailMessageData


class OAuth2EmailProvider(BaseEmailProvider):
    """Abstraction hook for OAuth 2.0 / XOAUTH2 mailbox integration (e.g. Microsoft 365 / Google)."""

    def __init__(
        self,
        provider: str = "microsoft",
        client_id: str = "",
        tenant_id: str = "",
        client_secret: str = "",
    ) -> None:
        self.provider = provider
        self.client_id = client_id
        self.tenant_id = tenant_id
        self.client_secret = client_secret

    def test_connection(self) -> tuple[bool, str]:
        if not self.client_id:
            return False, "Kredensial OAuth 2.0 (Client ID) belum dikonfigurasi."
        return False, (
            f"Adapter OAuth 2.0 ({self.provider}) disiapkan sebagai abstraksi; "
            "implementasi token flow dijadwalkan pada tahap integrasi lanjut."
        )

    def fetch_proposal_messages(self, folder: str, limit: int = 20) -> list[EmailMessageData]:
        raise NotImplementedError(
            "Pengambilan pesan via OAuth 2.0 akan diaktifkan saat provider korporat ditetapkan."
        )
