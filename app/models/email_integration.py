"""Email integration ingestion models with duplicate Message-ID protection."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from sqlalchemy import (
    JSON,
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions import db
from app.models.base import TimestampMixin
from app.utils.datetime_utils import utc_now


class EmailMessage(TimestampMixin, db.Model):
    """Email fetched from configured proposal mailbox folder prior to/during registration."""

    __tablename__ = "email_messages"
    __table_args__ = (
        UniqueConstraint(
            "mailbox_account",
            "rfc_message_id",
            name="uq_email_messages_mailbox_account_rfc_message_id",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    mailbox_account: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    folder_name: Mapped[str] = mapped_column(
        String(120), nullable=False, default="INBOX/Proposal"
    )
    message_uid: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, index=True)
    rfc_message_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    sender_name: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    sender_email: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    subject: Mapped[str] = mapped_column(String(500), nullable=False)
    body_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, index=True
    )
    ingestion_status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="PENDING_REVIEW", index=True
    )
    has_attachments: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    processed_by: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    processed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    raw_headers_json: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)

    attachments: Mapped[list[EmailAttachment]] = relationship(
        "EmailAttachment",
        back_populates="email_message",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    processor = relationship("User", foreign_keys=[processed_by], lazy="joined")
    proposal = relationship("Proposal", back_populates="source_email", uselist=False)

    def __repr__(self) -> str:
        return f"<EmailMessage {self.rfc_message_id} ({self.ingestion_status})>"


class EmailAttachment(db.Model):
    """Attachment extracted from an ingested email message."""

    __tablename__ = "email_attachments"
    __table_args__ = (
        CheckConstraint("file_size_bytes >= 0", name="file_size_non_negative"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email_message_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("email_messages.id", ondelete="CASCADE"), nullable=False, index=True
    )
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_path: Mapped[str] = mapped_column(String(500), nullable=False)
    content_type: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    file_size_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    checksum_sha256: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    email_message: Mapped[EmailMessage] = relationship(
        "EmailMessage", back_populates="attachments"
    )

    def __repr__(self) -> str:
        return f"<EmailAttachment {self.file_name}>"
