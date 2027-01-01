
from decimal import Decimal, InvalidOperation

from database import find_invoice_history


def compare_amounts(current_amount, previous_amount):
    """Compare invoice amounts without floating-point errors."""

    if current_amount is None or previous_amount is None:
        return None

    try:
        current = Decimal(str(current_amount))
        previous = Decimal(str(previous_amount))

        if not current.is_finite() or not previous.is_finite():
            return None

    except (InvalidOperation, ValueError, TypeError):
        return None

    return abs(current - previous) <= Decimal("0.02")


def check_duplicate(invoice, db_path=None):
    """
    Check invoice history using vendor name and invoice number.

    A match is a duplicate candidate, not proof of fraud.
    Human review is required.
    """

    vendor = invoice.get("vendor_name")
    number = invoice.get("invoice_number")

    if not vendor or not str(vendor).strip():
        return {
            "status": "NEEDS_REVIEW",
            "message": "Vendor name is missing; duplicate check cannot run.",
            "matches": [],
        }

    if not number or not str(number).strip():
        return {
            "status": "NEEDS_REVIEW",
            "message": "Invoice number is missing; duplicate check cannot run.",
            "matches": [],
        }

    history = find_invoice_history(
        vendor,
        number,
        db_path=db_path
    )

    if not history:
        return {
            "status": "NO_MATCH",
            "message": "No matching invoice identity found in recorded history.",
            "matches": [],
        }

    matches = []

    for previous in history:
        same_amount = compare_amounts(
            invoice.get("total_amount"),
            previous.get("total_amount")
        )

        current_currency = str(
            invoice.get("currency") or ""
        ).strip().upper()

        previous_currency = str(
            previous.get("currency") or ""
        ).strip().upper()

        same_currency = (
            current_currency == previous_currency
            if current_currency and previous_currency
            else None
        )

        if same_amount is True and same_currency is True:
            match_type = "EXACT_DUPLICATE_CANDIDATE"

        elif same_amount is False or same_currency is False:
            match_type = "IDENTITY_MATCH_AMOUNT_OR_CURRENCY_DIFFERS"

        else:
            match_type = "IDENTITY_MATCH_AMOUNT_OR_CURRENCY_UNVERIFIED"

        matches.append({
            "previous_invoice_id": previous["id"],
            "previous_invoice_number": previous["invoice_number"],
            "previous_vendor": previous["vendor_name"],
            "previous_total": previous["total_amount"],
            "previous_currency": previous["currency"],
            "match_type": match_type,
        })

    return {
        "status": "POSSIBLE_DUPLICATE",
        "message": (
            "A previously recorded invoice has the same vendor "
            "and invoice number. Human review is required."
        ),
        "matches": matches,
    }
