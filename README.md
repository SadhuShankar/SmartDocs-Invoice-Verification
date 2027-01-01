
# Invoice That Almost Got Paid: Shankar Sadhu

## The problem, in my words

Invoice processing involves checking vendor details, invoice numbers, dates, line items, taxes, and total amounts. When this process is performed manually, errors can occur, duplicate invoices may go unnoticed, and incorrect payments may be processed.

I built SmartDocs, an invoice verification system that uses AI-assisted data extraction, OCR, validation rules, and duplicate detection to help identify potential invoice issues before payment processing.

The goal is to reduce manual checking and help human reviewers make better decisions. The system does not automatically approve payments.

## Questions I asked (and the answers), and questions I'd still ask

### Questions considered

1. **What information should be extracted from an invoice?**

   Vendor name, invoice number, invoice date, due date, line items, subtotal, tax, and total amount.

2. **How should scanned invoices be handled?**

   Use OCR to extract text from scanned PDF pages.

3. **How can duplicate invoices be identified?**

   Compare normalized vendor names and invoice numbers, along with invoice amounts and currency where available.

4. **What happens when required information is missing?**

   Flag the invoice for human review rather than assuming or generating missing values.

5. **Should AI approve invoices automatically?**

   No. AI assists with extraction, but validation and human review are required.

### Questions I'd still ask

- Should vendor details be verified against an official vendor master database?
- Should invoices be matched against purchase orders?
- What tolerance should be allowed for rounding differences?
- What additional duplicate detection rules should be applied?
- What approval workflow should be followed for high-risk invoices?
- Are there specific document formats and languages that must be supported?

## Assumptions I made

- Input documents are PDF invoices.
- Invoices may contain digital text or scanned images.
- Extracted information may be incomplete or incorrect.
- Missing or unclear information should not be guessed.
- Vendor names and invoice numbers are normalized before duplicate comparison.
- Small amount differences are handled using a defined tolerance.
- A validation result without configured issues does not prove invoice authenticity.
- Human review is required before saving an invoice.
- The application does not authorize or initiate payments.
- Synthetic invoice documents are used for testing.

## What I built and how to run it

I developed SmartDocs using:

- Python
- Streamlit
- Google Gemini API
- PyMuPDF
- Tesseract OCR
- Pydantic
- SQLite
- Pandas
- Pytest

### Main features

1. PDF invoice upload.
2. Digital PDF text extraction.
3. OCR for scanned invoices.
4. AI-assisted structured invoice extraction.
5. Required-field and financial validation.
6. Duplicate invoice detection.
7. Human review before saving.
8. Dashboard and invoice history.

### How to run

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd invoice-verification-system
```

Create and activate a virtual environment:

```bash
python -m venv venv
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure the `.env` file with your Gemini API key and Tesseract path.

Run the application:

```bash
streamlit run app.py
```

## How I checked it works

I tested the application using synthetic invoice examples.

### Manual verification

- Uploaded a valid invoice and checked extracted fields.
- Uploaded the same invoice again and checked duplicate detection.
- Uploaded a different invoice and checked that it was not incorrectly flagged as a duplicate.
- Changed invoice totals to verify financial validation.
- Removed required information to check missing-field warnings.
- Tested scanned invoice processing.
- Checked that human review was required before saving.

### Automated verification

I ran the Pytest test suite.

Previously reported result:

**10 tests passed.**

The tests covered invoice validation and duplicate detection.

## How I used AI tools

I used the Google Gemini API for structured extraction of invoice information from document text.

I also used AI assistance during development to:
- Understand implementation approaches.
- Debug Python and Streamlit errors.
- Improve code structure.
- Understand OCR and invoice validation.
- Review possible edge cases.

I treated AI-extracted information as potentially incorrect and implemented validation and human review rather than relying on AI output alone.

## What I'd do next with more time

- Integrate vendor master data verification.
- Implement purchase order matching.
- Improve OCR for low-quality scans.
- Add role-based access for reviewers.
- Introduce detailed audit logs.
- Expand automated testing with more edge cases.
- Add secure deployment and monitoring.
- Improve extraction accuracy across different invoice layouts.

## Demo: [Add your 3–5 minute video link]
