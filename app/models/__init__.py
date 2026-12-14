"""SQLAlchemy domain models package exporting all 27 tables."""

from app.models.auth import Permission, Role, RolePermission, User
from app.models.email_integration import EmailAttachment, EmailMessage
from app.models.evaluation import (
    EvaluationCriterion,
    EvaluationScore,
    ProposalApproval,
    ProposalEvaluation,
)
from app.models.governance import Notification, SopCategory, SopDocument
from app.models.letter import Letter, LetterTemplate
from app.models.master import Organization, ProposalCategory, ProposalChannel
from app.models.payment import (
    Payment,
    PaymentDocument,
    PaymentEntity,
    PaymentRequirement,
)
from app.models.proposal import Proposal, ProposalDocument, ProposalStatusHistory
from app.models.system import ActivityLog, SystemSetting

__all__ = [
    "User",
    "Role",
    "Permission",
    "RolePermission",
    "Organization",
    "Proposal",
    "ProposalChannel",
    "ProposalCategory",
    "ProposalDocument",
    "ProposalEvaluation",
    "EvaluationCriterion",
    "EvaluationScore",
    "ProposalApproval",
    "ProposalStatusHistory",
    "EmailMessage",
    "EmailAttachment",
    "LetterTemplate",
    "Letter",
    "PaymentEntity",
    "Payment",
    "PaymentRequirement",
    "PaymentDocument",
    "Notification",
    "SopCategory",
    "SopDocument",
    "ActivityLog",
    "SystemSetting",
]
