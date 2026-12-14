"""Governance models: notifications, sop_categories, and sop_documents."""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions import db
from app.models.base import SoftDeleteMixin, TimestampMixin
from app.utils.datetime_utils import utc_now


class Notification(db.Model):
    """Internal user notification for workflow transitions, assignments, and reminders."""

    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    proposal_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("proposals.id", ondelete="CASCADE"), nullable=True, index=True
    )
    notification_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    link_url: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    read_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False, index=True
    )

    user = relationship("User", foreign_keys=[user_id], lazy="select")
    proposal = relationship("Proposal", foreign_keys=[proposal_id], lazy="select")

    def mark_as_read(self) -> None:
        if not self.is_read:
            self.is_read = True
            self.read_at = utc_now()

    def __repr__(self) -> str:
        return f"<Notification user={self.user_id} read={self.is_read}>"


class SopCategory(TimestampMixin, db.Model):
    """Category grouping for Digital SOP guidance documents."""

    __tablename__ = "sop_categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    documents: Mapped[list[SopDocument]] = relationship(
        "SopDocument",
        back_populates="category",
        order_by="SopDocument.code.asc()",
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return f"<SopCategory {self.code}>"


class SopDocument(TimestampMixin, SoftDeleteMixin, db.Model):
    """Digital SOP guide article/procedure for staff and interns."""

    __tablename__ = "sop_documents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    category_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("sop_categories.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    version: Mapped[str] = mapped_column(String(30), nullable=False, default="1.0-prototype")
    target_role: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    content_markdown: Mapped[str] = mapped_column(Text, nullable=False)
    attachment_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    is_prototype_config: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_published: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False, index=True)
    created_by: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    category: Mapped[SopCategory] = relationship("SopCategory", back_populates="documents")
    creator = relationship("User", foreign_keys=[created_by], lazy="select")

    def __repr__(self) -> str:
        return f"<SopDocument {self.code}: {self.title}>"
