"""Master data models: organizations, proposal channels, and proposal categories."""

from __future__ import annotations

from typing import Optional

from sqlalchemy import Boolean, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions import db
from app.models.base import SoftDeleteMixin, TimestampMixin


class Organization(TimestampMixin, SoftDeleteMixin, db.Model):
    """External proposer or partner organization submitting sponsorship/donation proposals."""

    __tablename__ = "organizations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    organization_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    email: Mapped[Optional[str]] = mapped_column(String(150), nullable=True, index=True)
    phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    city: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, index=True)
    province: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    pic_name: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    pic_phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    pic_email: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    npwp: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)
    bank_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    bank_account_number: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    bank_account_holder: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    proposals = relationship("Proposal", back_populates="organization", lazy="select")

    def __repr__(self) -> str:
        return f"<Organization {self.name}>"


class ProposalChannel(TimestampMixin, db.Model):
    """Receiving channel master data (Penyerahan Langsung or Email)."""

    __tablename__ = "proposal_channels"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(30), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    requires_physical_location: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    proposals = relationship("Proposal", back_populates="received_channel", lazy="select")

    def __repr__(self) -> str:
        return f"<ProposalChannel {self.code}>"


class ProposalCategory(TimestampMixin, db.Model):
    """Event or program thematic category for proposals."""

    __tablename__ = "proposal_categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    proposal_type: Mapped[Optional[str]] = mapped_column(String(30), nullable=True, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    proposals = relationship("Proposal", back_populates="event_category", lazy="select")

    def __repr__(self) -> str:
        return f"<ProposalCategory {self.code}>"
