"""IMAP over TLS email provider skeleton."""

from __future__ import annotations

import imaplib
import ssl

from app.integrations.email.base import BaseEmailProvider, EmailMessageData


class ImapTlsEmailProvider(BaseEmailProvider):
    """Reads proposal emails via IMAP over TLS (Stage 5 full sync implementation)."""

    def __init__(
        self,
        host: str,
        port: int = 993,
        username: str = "",
        password: str = "",
        use_tls: bool = True,
    ) -> None:
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.use_tls = use_tls

    def test_connection(self) -> tuple[bool, str]:
        if not self.host or not self.username or not self.password:
            return False, "Konfigurasi host, username, atau password IMAP belum dilengkapi."
        if not self.use_tls:
            return False, "Koneksi IMAP wajib menggunakan TLS demi keamanan."

        ssl_context = ssl.create_default_context()
        try:
            with imaplib.IMAP4_SSL(self.host, self.port, ssl_context=ssl_context) as client:
                client.login(self.username, self.password)
                return True, f"Terhubung ke {self.host}:{self.port} melalui IMAP TLS."
        except Exception as exc:  # pragma: no cover - network-dependent
            return False, f"Gagal terhubung ke server IMAP: {exc}"

    def fetch_proposal_messages(self, folder: str, limit: int = 20) -> list[EmailMessageData]:
        raise NotImplementedError(
            "Sinkronisasi pesan IMAP akan diimplementasikan pada Tahap 5 (Modul Integrasi Email)."
        )
