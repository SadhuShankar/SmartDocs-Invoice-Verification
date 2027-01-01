
import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from contextlib import contextmanager


# Store the database inside the project's data folder
DATABASE_PATH = Path(__file__).parent / "data" / "invoices.db"


@contextmanager
def get_connection(db_path=None):
    """Create a database connection and close it safely."""

    path = Path(db_path) if db_path else DATABASE_PATH
    path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row

    try:
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def normalize_identity(value):
    """Normalize vendor names and invoice numbers for matching."""

    if not value:
        return ""

    return " ".join(str(value).strip().upper().split())


def initialize_database(db_path=None):
    """Create the invoice history table and index."""

    with get_connection(db_path) as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vendor_name TEXT NOT NULL,
                vendor_normalized TEXT NOT NULL,
                invoice_number TEXT NOT NULL,
                invoice_normalized TEXT NOT NULL,
                total_amount TEXT,
                currency TEXT,
                recorded_at TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_invoice_identity
            ON invoices (
                vendor_normalized,
                invoice_normalized
            )
        """)


def find_invoice_history(
    vendor_name,
    invoice_number,
    db_path=None
):
    """Find previously recorded invoices with the same identity."""

    vendor = normalize_identity(vendor_name)
    number = normalize_identity(invoice_number)

    if not vendor or not number:
        return []

    with get_connection(db_path) as connection:

        rows = connection.execute("""
            SELECT
                id,
                vendor_name,
                invoice_number,
                total_amount,
                currency,
                recorded_at
            FROM invoices
            WHERE vendor_normalized = ?
              AND invoice_normalized = ?
            ORDER BY id DESC
        """, (vendor, number)).fetchall()

    return [dict(row) for row in rows]


def save_invoice(invoice, db_path=None):
    """
    Record an invoice in history after human review.

    This function does not approve invoices or authorize payments.
    """

    vendor = invoice.get("vendor_name")
    number = invoice.get("invoice_number")

    if not vendor or not str(vendor).strip():
        raise ValueError("Vendor name is required.")

    if not number or not str(number).strip():
        raise ValueError("Invoice number is required.")

    vendor_normalized = normalize_identity(vendor)
    invoice_normalized = normalize_identity(number)

    recorded_at = datetime.now(timezone.utc).isoformat()

    with get_connection(db_path) as connection:

        cursor = connection.execute("""
            INSERT INTO invoices (
                vendor_name,
                vendor_normalized,
                invoice_number,
                invoice_normalized,
                total_amount,
                currency,
                recorded_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            str(vendor).strip(),
            vendor_normalized,
            str(number).strip(),
            invoice_normalized,
            (
                str(invoice["total_amount"])
                if invoice.get("total_amount") is not None
                else None
            ),
            invoice.get("currency"),
            recorded_at
        ))

        return cursor.lastrowid

