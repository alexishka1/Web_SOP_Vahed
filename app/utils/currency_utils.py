"""Indonesian Rupiah (IDR) currency formatting utilities."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


def format_idr(
    amount: Decimal | int | float | str | None,
    with_symbol: bool = True,
    decimal_places: int = 0,
) -> str:
    """Format numeric value as Indonesian Rupiah (e.g. 'Rp 15.000.000')."""
    if amount is None or amount == "":
        return "-"

    try:
        dec = Decimal(str(amount))
    except (InvalidOperation, ValueError):
        return "-"

    is_negative = dec < 0
    dec = abs(dec)

    quantizer = Decimal("1") if decimal_places <= 0 else Decimal(f"1.{'0' * decimal_places}")
    dec = dec.quantize(quantizer, rounding=ROUND_HALF_UP)

    formatted_us = f"{dec:,.{decimal_places}f}" if decimal_places > 0 else f"{dec:,.0f}"
    # Swap US separators (',' thousands, '.' decimal) to Indonesian ('.' thousands, ',' decimal).
    formatted_id = formatted_us.replace(",", "_").replace(".", ",").replace("_", ".")

    prefix = "Rp " if with_symbol else ""
    sign = "-" if is_negative else ""
    return f"{sign}{prefix}{formatted_id}"
