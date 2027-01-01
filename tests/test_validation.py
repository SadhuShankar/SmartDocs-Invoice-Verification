
from validation import validate_invoice


def sample_invoice():
    return {
        "vendor_name": "ABC Technologies Pvt Ltd",
        "invoice_number": "ABC-2027-001",
        "invoice_date": "2027-01-01",
        "due_date": "2027-01-15",
        "currency": "INR",
        "line_items": [
            {
                "description": "Software License",
                "quantity": 2,
                "unit_price": 5000,
                "amount": 10000,
            },
            {
                "description": "Technical Support",
                "quantity": 1,
                "unit_price": 2000,
                "amount": 2000,
            },
        ],
        "subtotal": 12000,
        "tax_amount": 2160,
        "total_amount": 14160,
    }


def test_valid_invoice():
    result = validate_invoice(sample_invoice())

    assert result["status"] == "NO_CONFIGURED_ISSUES"


def test_missing_invoice_number():
    invoice = sample_invoice()
    invoice["invoice_number"] = None

    result = validate_invoice(invoice)

    assert result["status"] == "HIGH_RISK_REVIEW"


def test_total_mismatch():
    invoice = sample_invoice()
    invoice["total_amount"] = 15000

    result = validate_invoice(invoice)

    assert any(
        issue["code"] == "TOTAL_MISMATCH"
        for issue in result["issues"]
    )


def test_line_item_mismatch():
    invoice = sample_invoice()
    invoice["line_items"][0]["amount"] = 9000

    result = validate_invoice(invoice)

    assert any(
        issue["code"] == "LINE_ITEM_MISMATCH"
        for issue in result["issues"]
    )


def test_invalid_date():
    invoice = sample_invoice()
    invoice["invoice_date"] = "2027-15-40"

    result = validate_invoice(invoice)

    assert any(
        issue["code"] == "INVALID_INVOICE_DATE"
        for issue in result["issues"]
    )


def test_due_date_before_invoice_date():
    invoice = sample_invoice()
    invoice["due_date"] = "2026-12-31"

    result = validate_invoice(invoice)

    assert any(
        issue["code"] == "DUE_DATE_BEFORE_INVOICE_DATE"
        for issue in result["issues"]
    )
