"""Database architecture, integrity, concurrency numbering, workflow, and seeder tests."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
from decimal import Decimal

import pytest
from sqlalchemy import create_engine, func, inspect, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from app.constants import (
    PROPOSAL_STATUS_LABELS,
    ROLE_ADMINISTRATOR,
    ROLE_FINANCE,
    ROLE_PIMPINAN,
    ROLE_STAFF_CORPORATE_STRATEGY,
    VALID_PROPOSAL_STATUSES,
)
from app.extensions import db
from app.models import (
    ActivityLog,
    EmailMessage,
    Organization,
    Payment,
    PaymentDocument,
    PaymentEntity,
    PaymentRequirement,
    Proposal,
    ProposalCategory,
    ProposalChannel,
    ProposalStatusHistory,
    Role,
    User,
)
from app.seeders import DEMO_PASSWORD, seed_database
from app.services.numbering_service import generate_registration_number
from app.services.proposal_workflow_service import (
    register_proposal,
    transition_proposal_status,
)

EXPECTED_27_TABLES = {
    "users",
    "roles",
    "permissions",
    "role_permissions",
    "organizations",
    "proposals",
    "proposal_channels",
    "proposal_categories",
    "proposal_documents",
    "proposal_evaluations",
    "evaluation_criteria",
    "evaluation_scores",
    "proposal_approvals",
    "proposal_status_histories",
    "email_messages",
    "email_attachments",
    "letter_templates",
    "letters",
    "payment_entities",
    "payments",
    "payment_requirements",
    "payment_documents",
    "notifications",
    "sop_categories",
    "sop_documents",
    "activity_logs",
    "system_settings",
}


def test_all_27_tables_created(app):
    inspector = inspect(db.engine)
    table_names = set(inspector.get_table_names())
    missing = EXPECTED_27_TABLES - table_names
    assert not missing, f"Tabel belum terbuat: {missing}"


def test_seeder_populates_exact_demo_dataset_and_is_idempotent(app):
    summary = seed_database(reset=True)
    assert summary["skipped"] is False
    assert summary["users"] == 5
    assert summary["organizations"] == 20
    assert summary["proposals"] == 50

    # Role composition check: 1 Admin, 2 Staff, 1 Pimpinan, 1 Finance
    role_counts = dict(
        db.session.execute(
            select(Role.code, func.count(User.id)).join(User, User.role_id == Role.id).group_by(Role.code)
        ).all()
    )
    assert role_counts == {
        ROLE_ADMINISTRATOR: 1,
        ROLE_STAFF_CORPORATE_STRATEGY: 2,
        ROLE_PIMPINAN: 1,
        ROLE_FINANCE: 1,
    }

    # Verify demo password and RBAC permissions
    admin_user = db.session.scalar(select(User).where(User.username == "admin.ruangmitra"))
    finance_user = db.session.scalar(select(User).where(User.username == "finance.treasury"))
    assert admin_user is not None and admin_user.check_password(DEMO_PASSWORD)
    assert admin_user.has_permission("user.manage")
    assert finance_user is not None and finance_user.has_permission("payment.verify")
    assert not finance_user.has_permission("user.manage")

    # Verify mix of types, channels, input methods, and all 14 statuses
    types = set(db.session.scalars(select(Proposal.proposal_type)).all())
    assert types == {"Sponsorship", "Donasi"}

    input_methods = set(db.session.scalars(select(Proposal.input_method)).all())
    assert input_methods == {"Manual", "Otomatis"}

    channel_codes = set(
        db.session.scalars(
            select(ProposalChannel.code).join(
                Proposal, Proposal.received_channel_id == ProposalChannel.id
            )
        ).all()
    )
    assert channel_codes == {"DIRECT", "EMAIL"}

    statuses = set(db.session.scalars(select(Proposal.current_status)).all())
    assert statuses == VALID_PROPOSAL_STATUSES

    # Verify all 3 payment entities have requirements & payments
    entity_codes = set(
        db.session.scalars(
            select(PaymentEntity.code).join(Payment, Payment.payment_entity_id == PaymentEntity.id)
        ).all()
    )
    assert entity_codes == {"BUMI", "KPC", "ARUTMIN"}

    # Every seeded proposal has chronological status history ending in current_status
    for proposal in db.session.scalars(select(Proposal)).all():
        histories = proposal.status_histories
        assert len(histories) >= 1
        assert histories[-1].new_status == proposal.current_status

    # Idempotency check (calling without reset skips safely)
    second = seed_database(reset=False)
    assert second["skipped"] is True
    assert db.session.scalar(select(func.count(Proposal.id))) == 50


def test_automatic_numbering_format_immutability_and_concurrency(tmp_path):
    # Use a temporary file-backed SQLite DB to test genuine multi-threaded concurrent sessions
    db_file = tmp_path / "concurrent_numbering.db"
    engine = create_engine(
        f"sqlite:///{db_file.as_posix()}",
        connect_args={"check_same_thread": False, "timeout": 15},
    )
    with engine.connect() as conn:
        conn.execute(text("PRAGMA journal_mode=WAL"))
        conn.execute(text("PRAGMA foreign_keys=ON"))
        conn.commit()

    db.metadata.create_all(engine)
    SessionFactory = sessionmaker(bind=engine)

    def _worker(_idx: int) -> str:
        session = SessionFactory()
        try:
            reg_no = generate_registration_number("Sponsorship", year=2026, session=session)
            session.commit()
            return reg_no
        finally:
            session.close()

    with ThreadPoolExecutor(max_workers=6) as pool:
        sp_numbers = list(pool.map(_worker, range(10)))

    assert len(sp_numbers) == 10
    assert len(set(sp_numbers)) == 10
    assert sorted(sp_numbers) == [f"SP-2026-{i:04d}" for i in range(1, 11)]

    # Verify Donasi sequence is independent from Sponsorship
    s = SessionFactory()
    try:
        dn1 = generate_registration_number("Donasi", year=2026, session=s)
        dn2 = generate_registration_number("Donasi", year=2026, session=s)
        s.commit()
        assert dn1 == "DN-2026-0001"
        assert dn2 == "DN-2026-0002"
    finally:
        s.close()
    engine.dispose()


def test_proposal_registration_number_immutability_and_workflow_transitions(app):
    seed_database(reset=True)
    staff = db.session.scalar(select(User).where(User.username == "staff.corsec1"))
    org = db.session.scalar(select(Organization))
    ch_email = db.session.scalar(select(ProposalChannel).where(ProposalChannel.code == "EMAIL"))
    cat = db.session.scalar(select(ProposalCategory))
    assert staff and org and ch_email and cat

    # Register as DRAFT (no permanent registration number yet)
    draft = register_proposal(
        proposal_type="Sponsorship",
        event_name="Forum Energi Muda 2026",
        received_date=date(2026, 12, 10),
        received_channel_id=ch_email.id,
        input_method="Otomatis",
        sender_name="Panitia Forum",
        requested_amount=Decimal("45000000"),
        created_by=staff.id,
        organization_id=org.id,
        event_category_id=cat.id,
        as_draft=True,
    )
    assert draft.current_status == "DRAFT"
    assert draft.registration_number is None
    assert draft.status_label == PROPOSAL_STATUS_LABELS["DRAFT"]

    # Verify draft -> VERIFICATION assigns sequential registration_number SP-2026-0026
    transition_proposal_status(
        draft, "VERIFICATION", changed_by=staff.id, notes="Draft email terverifikasi."
    )
    assert draft.current_status == "VERIFICATION"
    assert draft.registration_number == "SP-2026-0026"
    assert len(draft.status_histories) == 2

    # Attempting to mutate registration_number after registration is blocked
    draft.registration_number = "SP-2026-9999"
    with pytest.raises(ValueError, match="permanen"):
        db.session.commit()
    db.session.rollback()

    # Invalid workflow transition DRAFT/VERIFICATION -> PAID is rejected
    with pytest.raises(ValueError, match="tidak diizinkan"):
        transition_proposal_status(draft, "PAID", changed_by=staff.id)


def test_email_duplication_prevented_by_mailbox_and_message_id(app):
    dt = datetime(2026, 12, 14, 10, 0, tzinfo=timezone.utc)
    msg1 = EmailMessage(
        mailbox_account="proposal@example.local",
        folder_name="INBOX/Proposal",
        rfc_message_id="<dup-check-001@mitra.local>",
        sender_email="panitia@mitra.local",
        subject="Proposal A",
        received_at=dt,
    )
    db.session.add(msg1)
    db.session.commit()

    # Same mailbox + same Message-ID must fail
    dup_msg = EmailMessage(
        mailbox_account="proposal@example.local",
        folder_name="INBOX/Proposal",
        rfc_message_id="<dup-check-001@mitra.local>",
        sender_email="panitia@mitra.local",
        subject="Proposal A Duplikat",
        received_at=dt,
    )
    db.session.add(dup_msg)
    with pytest.raises(IntegrityError):
        db.session.commit()
    db.session.rollback()

    # Different mailbox + same Message-ID is permitted
    other_box = EmailMessage(
        mailbox_account="csr@example.local",
        folder_name="INBOX/Proposal",
        rfc_message_id="<dup-check-001@mitra.local>",
        sender_email="panitia@mitra.local",
        subject="Proposal A Mailbox Lain",
        received_at=dt,
    )
    db.session.add(other_box)
    db.session.commit()
    assert other_box.id is not None


def test_nominal_validation_soft_delete_and_referential_integrity(app):
    seed_database(reset=True)
    staff = db.session.scalar(select(User).where(User.username == "staff.corsec1"))
    org = db.session.scalar(select(Organization))
    ch_direct = db.session.scalar(select(ProposalChannel).where(ProposalChannel.code == "DIRECT"))
    assert staff and org and ch_direct

    # Negative amount rejected at model validation
    with pytest.raises(ValueError, match="negatif"):
        Proposal(
            proposal_type="Donasi",
            event_name="Uji Nominal Negatif",
            received_date=date(2026, 12, 14),
            received_channel_id=ch_direct.id,
            input_method="Manual",
            sender_name="Penguji",
            requested_amount=Decimal("-1000"),
            created_by=staff.id,
        )

    # Soft delete and restore on proposal
    proposal = db.session.scalar(select(Proposal).where(Proposal.current_status == "PAID"))
    assert proposal is not None
    assert proposal.is_deleted is False
    proposal.soft_delete()
    db.session.commit()
    assert proposal.is_deleted is True
    proposal.restore()
    db.session.commit()
    assert proposal.is_deleted is False

    # Referential integrity: cannot delete PaymentRequirement linked to PaymentDocument
    linked_doc = db.session.scalar(
        select(PaymentDocument).where(PaymentDocument.requirement_id.is_not(None))
    )
    assert linked_doc is not None
    req = db.session.get(PaymentRequirement, linked_doc.requirement_id)
    assert req is not None
    db.session.delete(req)
    with pytest.raises(IntegrityError):
        db.session.commit()
    db.session.rollback()
