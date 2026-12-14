"""Base model mixins and shared domain validators."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import DateTime
from sqlalchemy.orm import Mapped, mapped_column

from app.utils.datetime_utils import utc_now


class TimestampMixin:
    """Adds standardized UTC creation and update timestamps."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
    )


class SoftDeleteMixin:
    """Adds soft-delete timestamp and lifecycle helpers."""

    deleted_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        index=True,
    )

    @property
    def is_deleted(self) -> bool:
        return self.deleted_at is not None

    def soft_delete(self) -> None:
        self.deleted_at = utc_now()

    def restore(self) -> None:
        self.deleted_at = None


def validate_non_negative_amount(
    value: Decimal | int | float | str | None,
    field_label: str = "Nominal",
    allow_none: bool = True,
) -> Decimal | None:
    """Validate financial amounts as non-negative Decimal with 2-decimal precision."""
    if value is None or value == "":
        if allow_none:
            return None
        raise ValueError(f"{field_label} wajib diisi.")

    dec = value if isinstance(value, Decimal) else Decimal(str(value))
    if dec < Decimal("0"):
        raise ValueError(f"{field_label} tidak boleh bernilai negatif.")
    return dec.quantize(Decimal("0.01"))
