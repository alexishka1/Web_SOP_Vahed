"""Proposal evaluation and leadership approval models."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import (
    Boolean,
    CheckConstraint,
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
from app.models.base import TimestampMixin, validate_non_negative_amount
from app.utils.datetime_utils import utc_now


class EvaluationCriterion(TimestampMixin, db.Model):
    """Configurable prototype scoring criterion for proposal evaluation."""

    __tablename__ = "evaluation_criteria"
    __table_args__ = (
        CheckConstraint(
            "weight_percent >= 0 AND weight_percent <= 100",
            name="weight_percent_range",
        ),
        CheckConstraint("max_score > 0", name="max_score_positive"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    weight_percent: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    max_score: Mapped[int] = mapped_column(Integer, nullable=False, default=100)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    is_prototype_config: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    scores: Mapped[list[EvaluationScore]] = relationship(
        "EvaluationScore", back_populates="criterion", lazy="select"
    )

    def __repr__(self) -> str:
        return f"<EvaluationCriterion {self.code} ({self.weight_percent}%)>"


class ProposalEvaluation(TimestampMixin, db.Model):
    """Staff Corporate Strategy evaluation summary and recommendation."""

    __tablename__ = "proposal_evaluations"
    __table_args__ = (
        CheckConstraint("total_score >= 0", name="total_score_non_negative"),
        CheckConstraint(
            "recommended_amount IS NULL OR recommended_amount >= 0",
            name="recommended_amount_non_negative",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    proposal_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("proposals.id", ondelete="CASCADE"), nullable=False, index=True
    )
    evaluator_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    total_score: Mapped[Decimal] = mapped_column(
        Numeric(6, 2), nullable=False, default=Decimal("0.00")
    )
    recommendation: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    recommended_amount: Mapped[Optional[Decimal]] = mapped_column(Numeric(18, 2), nullable=True)
    summary_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    evaluated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False, index=True
    )
    is_final: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    proposal = relationship("Proposal", back_populates="evaluations")
    evaluator = relationship("User", foreign_keys=[evaluator_id], lazy="joined")
    scores: Mapped[list[EvaluationScore]] = relationship(
        "EvaluationScore",
        back_populates="evaluation",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    @validates("recommended_amount")
    def _validate_recommended_amount(
        self, _key: str, value: Decimal | int | float | str | None
    ) -> Decimal | None:
        return validate_non_negative_amount(
            value, field_label="Nominal rekomendasi", allow_none=True
        )

    def __repr__(self) -> str:
        return f"<ProposalEvaluation proposal={self.proposal_id} score={self.total_score}>"


class EvaluationScore(TimestampMixin, db.Model):
    """Per-criterion score breakdown for a proposal evaluation."""

    __tablename__ = "evaluation_scores"
    __table_args__ = (
        UniqueConstraint(
            "evaluation_id",
            "criteria_id",
            name="uq_evaluation_scores_evaluation_criterion",
        ),
        CheckConstraint("score >= 0", name="score_non_negative"),
        CheckConstraint("weighted_score >= 0", name="weighted_score_non_negative"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    evaluation_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("proposal_evaluations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    criteria_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("evaluation_criteria.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    score: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False)
    weighted_score: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    evaluation: Mapped[ProposalEvaluation] = relationship(
        "ProposalEvaluation", back_populates="scores"
    )
    criterion: Mapped[EvaluationCriterion] = relationship(
        "EvaluationCriterion", back_populates="scores", lazy="joined"
    )

    def __repr__(self) -> str:
        return f"<EvaluationScore eval={self.evaluation_id} criteria={self.criteria_id}>"


class ProposalApproval(TimestampMixin, db.Model):
    """Leadership decision (approved/rejected/returned) and approved Rupiah amount."""

    __tablename__ = "proposal_approvals"
    __table_args__ = (
        CheckConstraint(
            "decision IN ('APPROVED', 'REJECTED', 'RETURNED')",
            name="valid_approval_decision",
        ),
        CheckConstraint(
            "approved_amount IS NULL OR approved_amount >= 0",
            name="approved_amount_non_negative",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    proposal_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("proposals.id", ondelete="CASCADE"), nullable=False, index=True
    )
    evaluation_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("proposal_evaluations.id", ondelete="SET NULL"), nullable=True
    )
    approver_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    decision: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    approved_amount: Mapped[Optional[Decimal]] = mapped_column(Numeric(18, 2), nullable=True)
    decision_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    decided_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False, index=True
    )

    proposal = relationship("Proposal", back_populates="approvals")
    evaluation = relationship("ProposalEvaluation", lazy="select")
    approver = relationship("User", foreign_keys=[approver_id], lazy="joined")

    @validates("approved_amount")
    def _validate_approved_amount(
        self, _key: str, value: Decimal | int | float | str | None
    ) -> Decimal | None:
        return validate_non_negative_amount(
            value, field_label="Nominal disetujui", allow_none=True
        )

    def __repr__(self) -> str:
        return f"<ProposalApproval proposal={self.proposal_id} decision={self.decision}>"
