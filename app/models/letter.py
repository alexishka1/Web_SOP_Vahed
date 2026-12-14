"""Letter templates and generated response letter models."""

from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions import db
from app.models.base import SoftDeleteMixin, TimestampMixin


class LetterTemplate(TimestampMixin, db.Model):
    """Standardized corporate reply letter templates (approval/rejection/clarification)."""

    __tablename__ = "letter_templates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    letter_type: Mapped[str] = mapped_column(String(30), nullable=False, index=True)
    subject_template: Mapped[str] = mapped_column(String(255), nullable=False)
    body_template: Mapped[str] = mapped_column(Text, nullable=False)
    docx_template_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    is_prototype_config: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    letters: Mapped[list[Letter]] = relationship(
        "Letter", back_populates="template", lazy="select"
    )

    def __repr__(self) -> str:
        return f"<LetterTemplate {self.code} ({self.letter_type})>"


class Letter(TimestampMixin, SoftDeleteMixin, db.Model):
    """Issued official approval/rejection letter and delivery confirmation."""

    __tablename__ = "letters"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    proposal_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("proposals.id", ondelete="CASCADE"), nullable=False, index=True
    )
    template_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("letter_templates.id", ondelete="SET NULL"), nullable=True
    )
    letter_number: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False, index=True
    )
    letter_type: Mapped[str] = mapped_column(String(30), nullable=False, index=True)
    letter_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    recipient_name: Mapped[str] = mapped_column(String(150), nullable=False)
    recipient_organization: Mapped[str] = mapped_column(String(200), nullable=False)
    subject: Mapped[str] = mapped_column(String(255), nullable=False)
    body_content: Mapped[str] = mapped_column(Text, nullable=False)
    docx_file_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    pdf_file_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    delivery_status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="DRAFT", index=True
    )
    sent_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    delivery_method: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    delivery_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    organizer_confirmed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_by: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )

    proposal = relationship("Proposal", back_populates="letters")
    template: Mapped[Optional[LetterTemplate]] = relationship(
        "LetterTemplate", back_populates="letters", lazy="joined"
    )
    creator = relationship("User", foreign_keys=[created_by], lazy="select")

    def __repr__(self) -> str:
        return f"<Letter {self.letter_number} [{self.delivery_status}]>"
