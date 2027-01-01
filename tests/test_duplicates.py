
from database import initialize_database, save_invoice
from duplicate_detector import check_duplicate


def sample_invoice():
    return {
        "vendor_name": "ABC Technologies Pvt Ltd",
        "invoice_number": "ABC-2027-001",
        "total_amount": 14160,
        "currency": "INR",
    }


def setup_database(tmp_path):
    """Create a temporary database for each test."""

    db_path = tmp_path / "test_invoices.db"
    initialize_database(db_path)

    return db_path


def test_new_invoice_has_no_match(tmp_path):
    db_path = setup_database(tmp_path)

    result = check_duplicate(
        sample_invoice(),
        db_path=db_path
    )

    assert result["status"] == "NO_MATCH"


def test_exact_duplicate_candidate(tmp_path):
    db_path = setup_database(tmp_path)
    invoice = sample_invoice()

    save_invoice(invoice, db_path=db_path)

    result = check_duplicate(
        invoice,
        db_path=db_path
    )

    assert result["status"] == "POSSIBLE_DUPLICATE"

    assert (
        result["matches"][0]["match_type"]
        == "EXACT_DUPLICATE_CANDIDATE"
    )


def test_same_identity_different_amount(tmp_path):
    db_path = setup_database(tmp_path)

    save_invoice(
        sample_invoice(),
        db_path=db_path
    )

    new_invoice = sample_invoice()
    new_invoice["total_amount"] = 15000

    result = check_duplicate(
        new_invoice,
        db_path=db_path
    )

    assert result["status"] == "POSSIBLE_DUPLICATE"

    assert (
        result["matches"][0]["match_type"]
        == "IDENTITY_MATCH_AMOUNT_OR_CURRENCY_DIFFERS"
    )


def test_missing_invoice_number(tmp_path):
    db_path = setup_database(tmp_path)

    invoice = sample_invoice()
    invoice["invoice_number"] = None

    result = check_duplicate(
        invoice,
        db_path=db_path
    )

    assert result["status"] == "NEEDS_REVIEW"
