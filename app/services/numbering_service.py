"""Concurrency-safe automatic registration numbering service (SP-YYYY-NNNN / DN-YYYY-NNNN)."""

from __future__ import annotations

import threading
import time
from collections import defaultdict

from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.orm import Session

from app.constants import PROPOSAL_TYPE_PREFIXES
from app.extensions import db
from app.models.proposal import Proposal
from app.models.system import SystemSetting
from app.utils.datetime_utils import jakarta_now, utc_now

_SEQUENCE_LOCKS: dict[str, threading.Lock] = defaultdict(threading.Lock)
_LOCK_REGISTRY_GUARD = threading.Lock()


def _get_sequence_lock(sequence_key: str) -> threading.Lock:
    with _LOCK_REGISTRY_GUARD:
        return _SEQUENCE_LOCKS[sequence_key]


def get_sequence_setting_key(proposal_type: str, year: int) -> tuple[str, str]:
    """Return (prefix, system_setting_key) for proposal_type and year."""
    prefix = PROPOSAL_TYPE_PREFIXES.get(proposal_type)
    if not prefix:
        raise ValueError(f"Jenis proposal tidak dikenali untuk penomoran: '{proposal_type}'.")
    return prefix, f"reg_seq_{prefix}_{year}"


def _find_max_existing_sequence(session: Session, prefix: str, year: int) -> int:
    """Inspect existing registration_number rows for prefix-year to prevent collisions."""
    pattern = f"{prefix}-{year}-%"
    existing_numbers = session.scalars(
        select(Proposal.registration_number).where(
            Proposal.registration_number.like(pattern)
        )
    ).all()
    max_seq = 0
    expected_prefix = f"{prefix}-{year}-"
    for reg_no in existing_numbers:
        if not reg_no or not reg_no.startswith(expected_prefix):
            continue
        suffix = reg_no[len(expected_prefix) :]
        if suffix.isdigit():
            max_seq = max(max_seq, int(suffix))
    return max_seq


def _ensure_sequence_row(
    session: Session, setting_key: str, prefix: str, year: int
) -> SystemSetting:
    """Create sequence counter row in system_settings if absent (race-safe via savepoint)."""
    row = session.scalar(
        select(SystemSetting).where(SystemSetting.setting_key == setting_key)
    )
    if row is not None:
        return row

    initial_seq = _find_max_existing_sequence(session, prefix, year)
    try:
        with session.begin_nested():
            row = SystemSetting(
                setting_key=setting_key,
                setting_value=str(initial_seq),
                value_type="int",
                category="numbering",
                label=f"Counter Nomor Registrasi {prefix}-{year}",
                description=(
                    f"Penghitung otomatis berurutan untuk proposal {prefix} tahun {year}."
                ),
                is_prototype_config=False,
                is_editable=False,
            )
            session.add(row)
            session.flush()
            return row
    except IntegrityError:
        row = session.scalar(
            select(SystemSetting).where(SystemSetting.setting_key == setting_key)
        )
        assert row is not None
        return row


def generate_registration_number(
    proposal_type: str,
    year: int | None = None,
    session: Session | None = None,
) -> str:
    """Generate unique, sequential, concurrency-safe registration number.

    Format:
    - Sponsorship -> SP-YYYY-NNNN (e.g. SP-2026-0001)
    - Donasi      -> DN-YYYY-NNNN (e.g. DN-2026-0001)
    """
    target_year = year or jakarta_now().year
    prefix, setting_key = get_sequence_setting_key(proposal_type, target_year)
    active_session = session or db.session
    seq_lock = _get_sequence_lock(setting_key)

    with seq_lock:
        dialect = active_session.get_bind().dialect.name
        max_attempts = 15

        for attempt in range(max_attempts):
            try:
                _ensure_sequence_row(active_session, setting_key, prefix, target_year)

                if dialect == "postgresql":
                    # Row-level lock guarantees serialization across multiple PostgreSQL workers.
                    row = active_session.scalar(
                        select(SystemSetting)
                        .where(SystemSetting.setting_key == setting_key)
                        .with_for_update()
                    )
                    assert row is not None
                    current_seq = int(row.setting_value or "0")
                    max_existing = _find_max_existing_sequence(
                        active_session, prefix, target_year
                    )
                    next_seq = max(current_seq, max_existing) + 1
                    row.setting_value = str(next_seq)
                    active_session.flush()
                    return f"{prefix}-{target_year}-{next_seq:04d}"

                # Optimistic Compare-And-Swap (CAS) update loop for SQLite / generic engines.
                row = active_session.scalar(
                    select(SystemSetting).where(SystemSetting.setting_key == setting_key)
                )
                assert row is not None
                current_val = row.setting_value or "0"
                current_seq = int(current_val)
                max_existing = _find_max_existing_sequence(
                    active_session, prefix, target_year
                )
                next_seq = max(current_seq, max_existing) + 1

                result = active_session.execute(
                    update(SystemSetting)
                    .where(
                        SystemSetting.setting_key == setting_key,
                        SystemSetting.setting_value == current_val,
                    )
                    .values(setting_value=str(next_seq), updated_at=utc_now())
                )
                if result.rowcount == 1:
                    active_session.expire(row)
                    return f"{prefix}-{target_year}-{next_seq:04d}"
            except OperationalError as exc:
                if "locked" in str(exc).lower() and attempt < max_attempts - 1:
                    time.sleep(0.05 * (attempt + 1))
                    continue
                raise

        raise RuntimeError(
            f"Gagal menghasilkan nomor registrasi unik untuk {prefix}-{target_year} setelah beberapa percobaan."
        )


def sync_registration_sequence(
    proposal_type: str,
    year: int | None = None,
    session: Session | None = None,
) -> int:
    """Synchronize stored sequence counter with the highest existing registration_number."""
    target_year = year or jakarta_now().year
    prefix, setting_key = get_sequence_setting_key(proposal_type, target_year)
    active_session = session or db.session
    max_seq = _find_max_existing_sequence(active_session, prefix, target_year)
    row = _ensure_sequence_row(active_session, setting_key, prefix, target_year)
    row.setting_value = str(max(int(row.setting_value or "0"), max_seq))
    active_session.flush()
    return int(row.setting_value)
