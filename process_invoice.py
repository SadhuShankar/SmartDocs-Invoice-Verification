
from ocr_processor import extract_text_from_pdf
from invoice_extractor import extract_invoice_data
from validation import validate_invoice
from duplicate_detector import check_duplicate


def process_invoice(pdf_bytes: bytes, db_path=None) -> dict:
    """
    Process an uploaded invoice PDF.

    Workflow:
    1. Extract text from the PDF.
    2. Extract structured invoice data using Gemini.
    3. Run deterministic validation checks.
    4. Check previously recorded invoice history.
    5. Return results for human review.

    This function never approves or pays an invoice.
    """

    if not pdf_bytes:
        raise ValueError("Uploaded invoice PDF is empty.")

    # Step 1: Extract text using PDF extraction or OCR
    document_result = extract_text_from_pdf(pdf_bytes)

    extracted_text = document_result.get("text", "")

    if not extracted_text.strip():
        raise ValueError(
            "No readable text found. Please review the PDF manually."
        )

    # Step 2: Extract structured invoice data using Gemini
    invoice_data = extract_invoice_data(extracted_text)

    # Step 3: Validate extracted invoice information
    validation_result = validate_invoice(invoice_data)

    # Step 4: Check for previously recorded invoices
    duplicate_result = check_duplicate(
        invoice_data,
        db_path=db_path
    )

    # Step 5: Determine whether human review is required
    human_review_required = (
        validation_result["human_review_required"]
        or duplicate_result["status"] != "NO_MATCH"
    )

    return {
        "success": True,
        "invoice": invoice_data,
        "document": {
            "page_count": document_result["page_count"],
            "methods": document_result["methods"],
            "pages": document_result["pages"],
        },
        "validation": validation_result,
        "duplicate_check": duplicate_result,
        "human_review_required": human_review_required,
        "final_note": (
            "Processing completed. Human review is required before "
            "any payment decision. Automated checks do not establish "
            "invoice authenticity or authorize payment."
        ),
    }
