"""Core proposal, proposal documents, and status history models."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    event,
    inspect,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.constants import (
    INPUT_METHODS,
    PROPOSAL_STATUS_LABELS,
    PROPOSAL_TYPES,
    VALID_PROPOSAL_STATUSES,
)
from app.extensions import db
from app.models.base import SoftDeleteMixin, TimestampMixin, validate_non_negative_amount
from app.utils.datetime_utils import utc_now

_STATUS_CHECK_SQL = (
    "current_status IN ("
    + ", ".join(f"'{code}'" for code in sorted(VALID_PROPOSAL_STATUSES))
    + ")"
)


class Proposal(TimestampMixin, SoftDeleteMixin, db.Model):
    """Centralized sponsorship & donation proposal record."""

    __tablename__ = "proposals"
    __table_args__ = (
        CheckConstraint(
            "proposal_type IN ('Sponsorship', 'Donasi')",
            name="valid_proposal_type",
        ),
        CheckConstraint(
            "input_method IN ('Manual', 'Otomatis')",
            name="valid_input_method",
        ),
        CheckConstraint(_STATUS_CHECK_SQL, name="valid_current_status"),
        CheckConstraint("requested_amount >= 0", name="requested_amount_non_negative"),
        CheckConstraint(
            "approved_amount IS NULL OR approved_amount >= 0",
            name="approved_amount_non_negative",
        ),
        Index("ix_proposals_status_deleted", "current_status", "deleted_at"),
        Index("ix_proposals_type_received", "proposal_type", "received_date"),
        Index("ix_proposals_org_deleted", "organization_id", "deleted_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    registration_number: Mapped[Optional[str]] = mapped_column(
        String(30), unique=True, nullable=True, index=True
    )
    proposal_number: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, index=True)
    proposal_type: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    organization_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("organizations.id", ondelete="RESTRICT"), nullable=True, index=True
    )
    event_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    event_description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    event_category_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("proposal_categories.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )
    event_location: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    event_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True, index=True)
    received_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    received_channel_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("proposal_channels.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    input_method: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    sender_name: Mapped[str] = mapped_column(String(150), nullable=False)
    sender_email: Mapped[Optional[str]] = mapped_column(String(150), nullable=True, index=True)
    contact_person: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    contact_phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    requested_amount: Mapped[Decimal] = mapped_column(
        Numeric(18, 2), nullable=False, default=Decimal("0.00")
    )
    approved_amount: Mapped[Optional[Decimal]] = mapped_column(Numeric(18, 2), nullable=True)
    physical_archive_location: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    source_email_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("email_messages.id", ondelete="SET NULL"),
        unique=True,
        nullable=True,
        index=True,
    )
    assigned_staff_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    current_status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="RECEIVED", index=True
    )
    follow_up_deadline: Mapped[Optional[date]] = mapped_column(Date, nullable=True, index=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_by: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=True, index=True
    )

    organization = relationship("Organization", back_populates="proposals", lazy="joined")
    event_category = relationship("ProposalCategory", back_populates="proposals", lazy="joined")
    received_channel = relationship("ProposalChannel", back_populates="proposals", lazy="joined")
    source_email = relationship("EmailMessage", back_populates="proposal", lazy="select")
    assigned_staff = relationship("User", foreign_keys=[assigned_staff_id], lazy="joined")
    creator = relationship("User", foreign_keys=[created_by], lazy="select")

    documents: Mapped[list[ProposalDocument]] = relationship(
        "ProposalDocument",
        back_populates="proposal",
        cascade="all, delete-orphan",
        lazy="select",
    )
    status_histories: Mapped[list[ProposalStatusHistory]] = relationship(
        "ProposalStatusHistory",
        back_populates="proposal",
        cascade="all, delete-orphan",
        order_by="ProposalStatusHistory.changed_at.asc(), ProposalStatusHistory.id.asc()",
        lazy="select",
    )
    evaluations = relationship(
        "ProposalEvaluation",
        back_populates="proposal",
        cascade="all, delete-orphan",
        lazy="select",
    )
    approvals = relationship(
        "ProposalApproval",
        back_populates="proposal",
        cascade="all, delete-orphan",
        lazy="select",
    )
    letters = relationship(
        "Letter",
        back_populates="proposal",
        cascade="all, delete-orphan",
        lazy="select",
    )
    payments = relationship(
        "Payment",
        back_populates="proposal",
        cascade="all, delete-orphan",
        lazy="select",
    )

    @property
    def status_label(self) -> str:
        """Return localized Indonesian label for current_status."""
        return PROPOSAL_STATUS_LABELS.get(self.current_status, self.current_status)

    @validates("proposal_type")
    def _validate_proposal_type(self, _key: str, value: str) -> str:
        if value not in PROPOSAL_TYPES:
            raise ValueError(f"Jenis proposal tidak valid: '{value}'.")
        return value

    @validates("input_method")
    def _validate_input_method(self, _key: str, value: str) -> str:
        if value not in INPUT_METHODS:
            raise ValueError(f"Metode input tidak valid: '{value}'.")
        return value

    @validates("current_status")
    def _validate_current_status(self, _key: str, value: str) -> str:
        if value not in VALID_PROPOSAL_STATUSES:
            raise ValueError(f"Status proposal tidak valid: '{value}'.")
        return value

    @validates("requested_amount")
    def _validate_requested_amount(
        self, _key: str, value: Decimal | int | float | str | None
    ) -> Decimal:
        validated = validate_non_negative_amount(
            value, field_label="Nominal pengajuan", allow_none=False
        )
        assert validated is not None
        return validated

    @validates("approved_amount")
    def _validate_approved_amount(
        self, _key: str, value: Decimal | int | float | str | None
    ) -> Decimal | None:
        return validate_non_negative_amount(
            value, field_label="Nominal disetujui", allow_none=True
        )

    def __repr__(self) -> str:
        ident = self.registration_number or f"DRAFT#{self.id}"
        return f"<Proposal {ident} [{self.current_status}]>"


@event.listens_for(Proposal, "before_update")
def _prevent_registration_number_mutation(_mapper, _connection, target: Proposal) -> None:
    """Ensure registration_number cannot be altered once assigned and persisted."""
    state = inspect(target)
    hist = state.attrs.registration_number.history
    if hist.has_changes() and hist.deleted and hist.deleted[0] is not None:
        old_number = hist.deleted[0]
        new_number = hist.added[0] if hist.added else None
        if new_number != old_number:
            raise ValueError(
                f"Nomor registrasi '{old_number}' bersifat permanen dan tidak dapat diubah."
            )


class ProposalDocument(TimestampMixin, SoftDeleteMixin, db.Model):
    """Uploaded scan or supporting document linked to a proposal."""

    __tablename__ = "proposal_documents"
    __table_args__ = (
        CheckConstraint("file_size_bytes >= 0", name="file_size_non_negative"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    proposal_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("proposals.id", ondelete="CASCADE"), nullable=False, index=True
    )
    document_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_path: Mapped[str] = mapped_column(String(500), nullable=False)
    mime_type: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    file_size_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    source_email_attachment_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("email_attachments.id", ondelete="SET NULL"), nullable=True
    )
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    uploaded_by: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    proposal: Mapped[Proposal] = relationship("Proposal", back_populates="documents")
    source_attachment = relationship("EmailAttachment", lazy="select")
    uploader = relationship("User", foreign_keys=[uploaded_by], lazy="select")

    def __repr__(self) -> str:
        return f"<ProposalDocument {self.file_name} (proposal={self.proposal_id})>"


class ProposalStatusHistory(db.Model):
    """Immutable timeline tracking every status change on a proposal."""

    __tablename__ = "proposal_status_histories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    proposal_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("proposals.id", ondelete="CASCADE"), nullable=False, index=True
    )
    previous_status: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)
    new_status: Mapped[str] = mapped_column(String(30), nullable=False, index=True)
    changed_by: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    changed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False, index=True
    )
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    proposal: Mapped[Proposal] = relationship("Proposal", back_populates="status_histories")
    actor = relationship("User", foreign_keys=[changed_by], lazy="joined")

    @property
    def previous_status_label(self) -> str:
        if not self.previous_status:
            return "-"
        return PROPOSAL_STATUS_LABELS.get(self.previous_status, self.previous_status)

    @property
    def new_status_label(self) -> str:
        return PROPOSAL_STATUS_LABELS.get(self.new_status, self.new_status)

    def __repr__(self) -> str:
        return (
            f"<ProposalStatusHistory proposal={self.proposal_id} "
            f"{self.previous_status}->{self.new_status}>"
        )
