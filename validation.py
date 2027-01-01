
from datetime import date
from decimal import Decimal, InvalidOperation


TOLERANCE = Decimal("0.02")

REQUIRED_FIELDS = [
    "vendor_name",
    "invoice_number",
    "invoice_date",
    "total_amount",
]


def to_decimal(value):
    """Safely convert numeric values to Decimal."""

    if value is None or isinstance(value, bool):
        return None

    try:
        amount = Decimal(str(value))

        if not amount.is_finite():
            return None

        return amount

    except (InvalidOperation, ValueError, TypeError):
        return None


def add_issue(issues, code, severity, message):
    issues.append({
        "code": code,
        "severity": severity,
        "message": message,
    })


def validate_invoice(invoice: dict) -> dict:
    """
    Validate extracted invoice data using deterministic rules.

    These checks do not establish invoice authenticity
    or authorize payment.
    """

    if not isinstance(invoice, dict):
        raise TypeError("Invoice data must be a dictionary.")

    issues = []

    # 1. Required fields
    for field in REQUIRED_FIELDS:
        value = invoice.get(field)

        if value is None or (
            isinstance(value, str) and not value.strip()
        ):
            add_issue(
                issues,
                f"MISSING_{field.upper()}",
                "HIGH",
                f"Required field is missing: {field}."
            )

    # 2. Date validation
    invoice_date = None
    due_date = None

    for field in ["invoice_date", "due_date"]:
        value = invoice.get(field)

        if value:
            try:
                parsed_date = date.fromisoformat(value)

                if field == "invoice_date":
                    invoice_date = parsed_date
                else:
                    due_date = parsed_date

            except (ValueError, TypeError):
                add_issue(
                    issues,
                    f"INVALID_{field.upper()}",
                    "HIGH",
                    f"{field} is not a valid YYYY-MM-DD date."
                )

    if invoice_date and due_date and due_date < invoice_date:
        add_issue(
            issues,
            "DUE_DATE_BEFORE_INVOICE_DATE",
            "HIGH",
            "Due date is earlier than invoice date."
        )

    # 3. Validate monetary fields
    monetary_fields = [
        "subtotal",
        "discount_amount",
        "tax_amount",
        "shipping_amount",
        "total_amount",
    ]

    amounts = {}

    for field in monetary_fields:
        value = invoice.get(field)
        amount = to_decimal(value)
        amounts[field] = amount

        if value is not None and amount is None:
            add_issue(
                issues,
                f"INVALID_{field.upper()}",
                "HIGH",
                f"{field} is not a valid numeric amount."
            )

        if amount is not None and amount < 0:
            add_issue(
                issues,
                f"NEGATIVE_{field.upper()}",
                "HIGH",
                f"{field} cannot be negative."
            )

    subtotal = amounts["subtotal"]
    discount = amounts["discount_amount"]
    tax = amounts["tax_amount"]
    shipping = amounts["shipping_amount"]
    total = amounts["total_amount"]

    # 4. Validate discount
    if (
        subtotal is not None
        and discount is not None
        and discount > subtotal
    ):
        add_issue(
            issues,
            "DISCOUNT_EXCEEDS_SUBTOTAL",
            "HIGH",
            "Discount cannot exceed subtotal."
        )

    # 5. Validate tax rate
    tax_rate = to_decimal(invoice.get("tax_rate"))

    if invoice.get("tax_rate") is not None:
        if tax_rate is None or tax_rate < 0 or tax_rate > 100:
            add_issue(
                issues,
                "INVALID_TAX_RATE",
                "MEDIUM",
                "Tax rate must be between 0 and 100."
            )

    # 6. Validate line items
    line_items = invoice.get("line_items", [])

    if not isinstance(line_items, list):
        add_issue(
            issues,
            "INVALID_LINE_ITEMS",
            "HIGH",
            "Line items must be provided as a list."
        )
        line_items = []

    if not line_items:
        add_issue(
            issues,
            "NO_LINE_ITEMS_EXTRACTED",
            "MEDIUM",
            "No line items were extracted. Manual review is required."
        )

    line_amounts = []
    complete_line_amounts = True

    for index, item in enumerate(line_items, start=1):

        if not isinstance(item, dict):
            add_issue(
                issues,
                "INVALID_LINE_ITEM",
                "HIGH",
                f"Line item {index} has an invalid format."
            )
            complete_line_amounts = False
            continue

        quantity = to_decimal(item.get("quantity"))
        unit_price = to_decimal(item.get("unit_price"))
        amount = to_decimal(item.get("amount"))

        if amount is not None:
            line_amounts.append(amount)
        else:
            complete_line_amounts = False

        if quantity is not None and quantity <= 0:
            add_issue(
                issues,
                "INVALID_QUANTITY",
                "HIGH",
                f"Line item {index} has a non-positive quantity."
            )

        if unit_price is not None and unit_price < 0:
            add_issue(
                issues,
                "INVALID_UNIT_PRICE",
                "HIGH",
                f"Line item {index} has a negative unit price."
            )

        if quantity is not None and unit_price is not None:
            expected_amount = quantity * unit_price

            if amount is None:
                add_issue(
                    issues,
                    "MISSING_LINE_AMOUNT",
                    "MEDIUM",
                    f"Line item {index} amount is missing."
                )

            elif abs(expected_amount - amount) > TOLERANCE:
                add_issue(
                    issues,
                    "LINE_ITEM_MISMATCH",
                    "HIGH",
                    f"Line item {index}: quantity × unit price "
                    f"does not match its amount."
                )

    # 7. Compare line items with subtotal
    if subtotal is not None and line_items:

        if complete_line_amounts and len(line_amounts) == len(line_items):

            calculated_subtotal = sum(
                line_amounts,
                Decimal("0")
            )

            if abs(calculated_subtotal - subtotal) > TOLERANCE:
                add_issue(
                    issues,
                    "SUBTOTAL_MISMATCH",
                    "HIGH",
                    "Sum of line-item amounts does not match subtotal."
                )

        else:
            add_issue(
                issues,
                "INCOMPLETE_LINE_AMOUNTS",
                "MEDIUM",
                "Line-item subtotal comparison is incomplete."
            )

    # 8. Validate total calculation
    if subtotal is not None and total is not None:

        discount_value = discount or Decimal("0")
        tax_value = tax or Decimal("0")
        shipping_value = shipping or Decimal("0")

        expected_total = (
            subtotal
            - discount_value
            + tax_value
            + shipping_value
        )

        if (
            discount is not None
            or tax is not None
            or shipping is not None
        ):
            if abs(expected_total - total) > TOLERANCE:
                add_issue(
                    issues,
                    "TOTAL_MISMATCH",
                    "HIGH",
                    "Subtotal minus discount plus tax and shipping "
                    "does not match total."
                )

        else:
            add_issue(
                issues,
                "INCOMPLETE_TOTAL_CHECK",
                "MEDIUM",
                "Tax, discount and shipping information is incomplete. "
                "Total calculation could not be fully verified."
            )

    # 9. Determine review status
    if any(issue["severity"] == "HIGH" for issue in issues):
        status = "HIGH_RISK_REVIEW"

    elif issues:
        status = "NEEDS_REVIEW"

    else:
        status = "NO_CONFIGURED_ISSUES"

    return {
        "status": status,
        "issue_count": len(issues),
        "issues": issues,
        "human_review_required": status != "NO_CONFIGURED_ISSUES",
        "approval_note": (
            "No configured consistency issues detected. "
            "This does not prove invoice authenticity or authorize payment."
        ),
    }
