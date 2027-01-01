
from invoice_extractor import extract_invoice_data

sample_invoice = """
ABC Technologies Pvt Ltd

INVOICE
Invoice Number: ABC-2027-001
Invoice Date: 2027-01-01
Due Date: 2027-01-15

Description       Quantity    Unit Price    Amount
Software License     2          5000         10000
Technical Support    1          2000          2000

Subtotal: 12000
GST: 2160
Grand Total: 14160

Currency: INR
"""

try:
    result = extract_invoice_data(sample_invoice)

    print("\n--- EXTRACTED INVOICE DATA ---")
    print(result)

except Exception as error:
    print(f"Extraction failed: {error}")
