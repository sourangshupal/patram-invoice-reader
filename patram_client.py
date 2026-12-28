"""Shared parsing and deterministic review logic for Patram Playground invoice JSON.

This module is the single implementation used by both the CLI
(``validate_response.py``) and the Streamlit app (``app.py``).

Data flow: raw JSON text -> ``parse_invoice`` (Pydantic v2 schema) ->
``review_flags`` (deterministic arithmetic/missing-data checks) ->
``review_status`` / ``draft_json``.
"""

from __future__ import annotations

import json
from datetime import date
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, PlainSerializer

PROMPT = (
    "Read this fictional invoice. Return exactly one JSON object, without Markdown, "
    "with keys invoice_number, invoice_date, seller, purchase_order_number, currency, "
    "line_items (each with description, quantity, unit_price, line_total), subtotal, "
    "tax, grand_total, payment_status, and missing_or_unreadable (list of field names). "
    "Extract every row, use YYYY-MM-DD for the date, numeric amounts in INR, and PAID "
    "or UNPAID only if explicitly shown. Copy printed amounts exactly; do not "
    "recalculate or guess. Use null for missing or unreadable values."
)

# Exact money: at most two decimal places, never negative, never NaN/inf.
# Serialized back to JSON as a decimal string so drafts keep full precision.
Money = Annotated[
    Decimal,
    Field(ge=0, allow_inf_nan=False, decimal_places=2),
    PlainSerializer(lambda value: str(value), return_type=str, when_used="json"),
]

# Positive whole-unit count. Strict mode rejects booleans, fractional and
# string values; ``None`` is handled by the nullable union on the field.
Quantity = Annotated[int, Field(gt=0, strict=True)]


def _reject_nonfinite_constant(value: str) -> None:
    """Called by json.loads for Infinity / -Infinity / NaN literals."""
    raise ValueError(f"non-finite numeric value {value!r} is not allowed")


def _object_without_duplicate_keys(pairs: list[tuple[str, object]]) -> dict:
    obj: dict[str, object] = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"duplicate JSON key {key!r}")
        obj[key] = value
    return obj


class LineItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    description: str | None
    quantity: Quantity | None
    unit_price: Money | None
    line_total: Money | None


class Invoice(BaseModel):
    model_config = ConfigDict(extra="forbid")

    invoice_number: str | None
    invoice_date: date | None
    seller: str | None
    purchase_order_number: str | None
    currency: Literal["INR"] | None
    line_items: list[LineItem]
    subtotal: Money | None
    tax: Money | None
    grand_total: Money | None
    payment_status: Literal["PAID", "UNPAID"] | None
    missing_or_unreadable: list[str]


def parse_invoice(raw: str) -> Invoice:
    """Parse raw JSON text into an :class:`Invoice`.

    Raises ``ValueError`` (including Pydantic's ``ValidationError``, which is a
    ``ValueError`` subclass) for invalid JSON, non-object input, duplicate keys,
    non-finite numbers and schema violations. The raw response is never modified
    or normalized in place.
    """
    try:
        data = json.loads(
            raw,
            parse_float=Decimal,
            parse_constant=_reject_nonfinite_constant,
            object_pairs_hook=_object_without_duplicate_keys,
        )
    except (json.JSONDecodeError, ValueError) as exc:
        raise ValueError(f"invalid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("expected exactly one top-level JSON object")
    return Invoice.model_validate(data)


def _missing(value: object) -> bool:
    """True for None and for blank/whitespace-only strings."""
    if value is None:
        return True
    if isinstance(value, str):
        return not value.strip()
    return False


def _money(value: Decimal | None) -> str:
    return f"{value:.2f}"


def review_flags(invoice: Invoice) -> list[str]:
    """Deterministic business checks. Plain English, stable order.

    These checks never invent values: if an operand is missing, the missing
    value is flagged and no arithmetic is reported for that check.
    """
    flags: list[str] = []

    # 1. Required business values absent or blank.
    if _missing(invoice.invoice_number):
        flags.append("Missing invoice number.")
    if _missing(invoice.invoice_date):
        flags.append("Missing invoice date.")
    if _missing(invoice.seller):
        flags.append("Missing seller.")
    if _missing(invoice.purchase_order_number):
        flags.append("Missing purchase order number.")
    if _missing(invoice.currency):
        flags.append("Missing currency.")
    if _missing(invoice.payment_status):
        flags.append("Missing payment status.")
    if _missing(invoice.subtotal):
        flags.append("Missing subtotal.")
    if _missing(invoice.tax):
        flags.append("Missing tax.")
    if _missing(invoice.grand_total):
        flags.append("Missing grand total.")

    # 1b. Line items: presence and per-row completeness.
    if not invoice.line_items:
        flags.append("No line items extracted.")
    for row_number, row in enumerate(invoice.line_items, start=1):
        if _missing(row.description):
            flags.append(f"Row {row_number}: missing description.")
        if row.quantity is None:
            flags.append(f"Row {row_number}: missing quantity.")
        if row.unit_price is None:
            flags.append(f"Row {row_number}: missing unit price.")
        if row.line_total is None:
            flags.append(f"Row {row_number}: missing line total.")

        # 2. Row arithmetic: quantity * unit_price vs printed line_total.
        if row.quantity is not None and row.unit_price is not None and row.line_total is not None:
            expected = Decimal(row.quantity) * row.unit_price
            if expected != row.line_total:
                difference = abs(row.line_total - expected)
                flags.append(
                    f"Row {row_number} line total mismatch: expected INR {_money(expected)}, "
                    f"printed INR {_money(row.line_total)}, difference INR {_money(difference)}."
                )

    # 3. Sum of printed line totals vs printed subtotal.
    if invoice.line_items and invoice.subtotal is not None:
        if all(row.line_total is not None for row in invoice.line_items):
            summed = sum((row.line_total for row in invoice.line_items), Decimal(0))
            if summed != invoice.subtotal:
                difference = abs(invoice.subtotal - summed)
                flags.append(
                    f"Subtotal mismatch: sum of line totals INR {_money(summed)}, "
                    f"printed subtotal INR {_money(invoice.subtotal)}, "
                    f"difference INR {_money(difference)}."
                )

    # 4. subtotal + tax vs printed grand total.
    if (
        invoice.subtotal is not None
        and invoice.tax is not None
        and invoice.grand_total is not None
    ):
        expected = invoice.subtotal + invoice.tax
        if expected != invoice.grand_total:
            difference = abs(invoice.grand_total - expected)
            flags.append(
                f"Grand total mismatch: expected INR {_money(expected)}, "
                f"printed INR {_money(invoice.grand_total)}, "
                f"difference INR {_money(difference)}."
            )

    # 5. Model-reported missing/unreadable fields, using the label as supplied
    #    (may be a printed label such as "Purchase order no.", not a schema key).
    for label in invoice.missing_or_unreadable:
        if isinstance(label, str) and label.strip():
            text = label.strip()
            flags.append(
                f"Model reported missing or unreadable: {text}"
                f"{'' if text.endswith('.') else '.'}"
            )

    return flags


def review_status(flags: list[str]) -> str:
    """CHECKS_PASSED when there are no flags, otherwise NEEDS_REVIEW."""
    return "NEEDS_REVIEW" if flags else "CHECKS_PASSED"


def draft_json(invoice: Invoice) -> str:
    """Serialize the extracted invoice as a draft.

    Exports the extracted values (not corrected figures): dates as ISO strings,
    money as decimal strings, nulls preserved, quantities as integers.
    """
    return invoice.model_dump_json(indent=2)
