"""Payment entities (BUMI, KPC, Arutmin), requirements, payments, and documents."""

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
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.extensions import db
from app.models.base import SoftDeleteMixin, TimestampMixin, validate_non_negative_amount


class PaymentEntity(TimestampMixin, db.Model):
    """Corporate paying entity master data (BUMI, KPC, Arutmin Indonesia)."""

    __tablename__ = "payment_entities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(30), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    short_name: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    requirements: Mapped[list[PaymentRequirement]] = relationship(
        "PaymentRequirement",
        back_populates="payment_entity",
        cascade="all, delete-orphan",
        order_by="PaymentRequirement.display_order.asc()",
        lazy="selectin",
    )
    payments: Mapped[list[Payment]] = relationship(
        "Payment", back_populates="payment_entity", lazy="select"
    )

    def __repr__(self) -> str:
        return f"<PaymentEntity {self.code}: {self.name}>"


class PaymentRequirement(TimestampMixin, db.Model):
    """Entity-specific administrative payment document requirement managed by Administrator."""

    __tablename__ = "payment_requirements"
    __table_args__ = (
        UniqueConstraint(
            "payment_entity_id",
            "document_code",
            name="uq_payment_requirements_entity_doc_code",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    payment_entity_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("payment_entities.id", ondelete="CASCADE"), nullable=False, index=True
    )
    document_code: Mapped[str] = mapped_column(String(50), nullable=False)
    document_name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_mandatory: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    is_prototype_config: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    payment_entity: Mapped[PaymentEntity] = relationship(
        "PaymentEntity", back_populates="requirements"
    )

    def __repr__(self) -> str:
        return f"<PaymentRequirement entity={self.payment_entity_id} {self.document_code}>"


class Payment(TimestampMixin, SoftDeleteMixin, db.Model):
    """Administrative tracking of approved proposal payment (actual transfer is external)."""

    __tablename__ = "payments"
    __table_args__ = (
        CheckConstraint("approved_amount >= 0", name="approved_amount_non_negative"),
        CheckConstraint(
            "paid_amount IS NULL OR paid_amount >= 0",
            name="paid_amount_non_negative",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    proposal_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("proposals.id", ondelete="CASCADE"), nullable=False, index=True
    )
    payment_entity_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("payment_entities.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    payment_reference: Mapped[Optional[str]] = mapped_column(
        String(100), unique=True, nullable=True, index=True
    )
    approved_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    paid_amount: Mapped[Optional[Decimal]] = mapped_column(Numeric(18, 2), nullable=True)
    payment_status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="WAITING_DOCUMENTS", index=True
    )
    beneficiary_name: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    beneficiary_bank: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    beneficiary_account: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)
    docs_submitted_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    verified_by: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    verified_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    payment_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True, index=True)
    payment_proof_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    external_transfer_reference: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    finance_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_by: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )

    proposal = relationship("Proposal", back_populates="payments")
    payment_entity: Mapped[PaymentEntity] = relationship(
        "PaymentEntity", back_populates="payments", lazy="joined"
    )
    verifier = relationship("User", foreign_keys=[verified_by], lazy="select")
    creator = relationship("User", foreign_keys=[created_by], lazy="select")
    documents: Mapped[list[PaymentDocument]] = relationship(
        "PaymentDocument",
        back_populates="payment",
        cascade="all, delete-orphan",
        lazy="select",
    )

    @validates("approved_amount")
    def _validate_approved_amount(
        self, _key: str, value: Decimal | int | float | str | None
    ) -> Decimal:
        validated = validate_non_negative_amount(
            value, field_label="Nominal pembayaran disetujui", allow_none=False
        )
        assert validated is not None
        return validated

    @validates("paid_amount")
    def _validate_paid_amount(
        self, _key: str, value: Decimal | int | float | str | None
    ) -> Decimal | None:
        return validate_non_negative_amount(
            value, field_label="Nominal dibayarkan", allow_none=True
        )

    def __repr__(self) -> str:
        return f"<Payment proposal={self.proposal_id} status={self.payment_status}>"


class PaymentDocument(TimestampMixin, SoftDeleteMixin, db.Model):
    """Submitted administrative payment document verified by Finance."""

    __tablename__ = "payment_documents"
    __table_args__ = (
        CheckConstraint("file_size_bytes >= 0", name="file_size_non_negative"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    payment_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("payments.id", ondelete="CASCADE"), nullable=False, index=True
    )
    requirement_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("payment_requirements.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )
    document_title: Mapped[str] = mapped_column(String(150), nullable=False)
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_path: Mapped[str] = mapped_column(String(500), nullable=False)
    mime_type: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    file_size_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    verification_status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="PENDING", index=True
    )
    verified_by: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    verified_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    verification_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    uploaded_by: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    payment: Mapped[Payment] = relationship("Payment", back_populates="documents")
    requirement: Mapped[Optional[PaymentRequirement]] = relationship(
        "PaymentRequirement", lazy="joined"
    )
    verifier = relationship("User", foreign_keys=[verified_by], lazy="select")
    uploader = relationship("User", foreign_keys=[uploaded_by], lazy="select")

    def __repr__(self) -> str:
        return f"<PaymentDocument {self.document_title} [{self.verification_status}]>"
