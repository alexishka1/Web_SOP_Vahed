"""Proposal workflow state machine and status history service."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Optional

from sqlalchemy.orm import Session

from app.constants import (
    ALLOWED_STATUS_TRANSITIONS,
    PROPOSAL_STATUS_LABELS,
    VALID_PROPOSAL_STATUSES,
)
from app.extensions import db
from app.models.proposal import Proposal, ProposalStatusHistory
from app.services.numbering_service import generate_registration_number
from app.utils.audit import record_activity


def get_status_label(status_code: str) -> str:
    """Return Indonesian label for a proposal status code."""
    return PROPOSAL_STATUS_LABELS.get(status_code, status_code)


def can_transition(current_status: str, next_status: str) -> bool:
    """Return True if transitioning from current_status to next_status is permitted."""
    if current_status not in VALID_PROPOSAL_STATUSES or next_status not in VALID_PROPOSAL_STATUSES:
        return False
    return next_status in ALLOWED_STATUS_TRANSITIONS.get(current_status, frozenset())


def validate_status_transition(current_status: str, next_status: str) -> None:
    """Raise ValueError in Indonesian if the requested status transition is invalid."""
    if next_status not in VALID_PROPOSAL_STATUSES:
        raise ValueError(f"Status tujuan '{next_status}' tidak dikenali.")
    if current_status == next_status:
        raise ValueError(
            f"Proposal sudah berada pada status '{get_status_label(current_status)}'."
        )
    if not can_transition(current_status, next_status):
        raise ValueError(
            f"Perpindahan status dari '{get_status_label(current_status)}' "
            f"ke '{get_status_label(next_status)}' tidak diizinkan oleh alur SOP."
        )


def register_proposal(
    *,
    proposal_type: str,
    event_name: str,
    received_date: date,
    received_channel_id: int,
    input_method: str,
    sender_name: str,
    requested_amount: Decimal | int | float,
    created_by: int | None,
    organization_id: int | None = None,
    event_category_id: int | None = None,
    proposal_number: str | None = None,
    event_description: str | None = None,
    event_location: str | None = None,
    event_date: date | None = None,
    sender_email: str | None = None,
    contact_person: str | None = None,
    contact_phone: str | None = None,
    physical_archive_location: str | None = None,
    source_email_id: int | None = None,
    assigned_staff_id: int | None = None,
    follow_up_deadline: date | None = None,
    notes: str | None = None,
    as_draft: bool = False,
    session: Session | None = None,
    commit: bool = True,
) -> Proposal:
    """Create a proposal inside a transaction with initial history and optional auto numbering."""
    active_session = session or db.session
    initial_status = "DRAFT" if as_draft else "RECEIVED"
    reg_number = (
        None
        if as_draft
        else generate_registration_number(
            proposal_type=proposal_type,
            year=received_date.year,
            session=active_session,
        )
    )

    proposal = Proposal(
        registration_number=reg_number,
        proposal_number=proposal_number,
        proposal_type=proposal_type,
        organization_id=organization_id,
        event_name=event_name,
        event_description=event_description,
        event_category_id=event_category_id,
        event_location=event_location,
        event_date=event_date,
        received_date=received_date,
        received_channel_id=received_channel_id,
        input_method=input_method,
        sender_name=sender_name,
        sender_email=sender_email,
        contact_person=contact_person,
        contact_phone=contact_phone,
        requested_amount=requested_amount,
        physical_archive_location=physical_archive_location,
        source_email_id=source_email_id,
        assigned_staff_id=assigned_staff_id,
        current_status=initial_status,
        follow_up_deadline=follow_up_deadline,
        notes=notes,
        created_by=created_by,
    )
    active_session.add(proposal)
    active_session.flush()

    history = ProposalStatusHistory(
        proposal_id=proposal.id,
        previous_status=None,
        new_status=initial_status,
        changed_by=created_by,
        notes=(
            "Draft registrasi dibentuk otomatis dari integrasi email."
            if as_draft
            else f"Proposal didaftarkan dengan nomor {reg_number}."
        ),
    )
    active_session.add(history)

    if session is None:
        record_activity(
            module="proposals",
            action="create_draft" if as_draft else "register_proposal",
            user_id=created_by,
            entity_type="Proposal",
            entity_id=proposal.id,
            description=(
                f"Proposal '{proposal.event_name}' masuk dengan status "
                f"'{get_status_label(initial_status)}'."
            ),
            commit=False,
        )

    if commit:
        active_session.commit()
    return proposal


def transition_proposal_status(
    proposal: Proposal,
    new_status: str,
    changed_by: Optional[int],
    notes: Optional[str] = None,
    session: Session | None = None,
    commit: bool = True,
) -> ProposalStatusHistory:
    """Validate and apply a status transition, assigning registration_number if still DRAFT."""
    active_session = session or db.session
    previous_status = proposal.current_status
    validate_status_transition(previous_status, new_status)

    if proposal.registration_number is None and new_status != "DRAFT":
        proposal.registration_number = generate_registration_number(
            proposal_type=proposal.proposal_type,
            year=proposal.received_date.year,
            session=active_session,
        )

    proposal.current_status = new_status
    history = ProposalStatusHistory(
        proposal_id=proposal.id,
        previous_status=previous_status,
        new_status=new_status,
        changed_by=changed_by,
        notes=notes,
    )
    active_session.add(history)

    if session is None:
        record_activity(
            module="proposals",
            action="status_transition",
            user_id=changed_by,
            entity_type="Proposal",
            entity_id=proposal.id,
            description=(
                f"Status proposal {proposal.registration_number or proposal.id} berubah dari "
                f"'{get_status_label(previous_status)}' ke '{get_status_label(new_status)}'."
            ),
            metadata={"previous_status": previous_status, "new_status": new_status},
            commit=False,
        )

    if commit:
        active_session.commit()
    return history
