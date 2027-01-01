
import pymupdf

doc = pymupdf.open()
page = doc.new_page()

invoice_text = """
ABC TECHNOLOGIES PRIVATE LIMITED

TAX INVOICE

Invoice Number: ABC-2027-001
Invoice Date: 2027-01-01
Due Date: 2027-01-15

Bill To: City Council

Description          Quantity    Unit Price    Amount
Software License         2          5000       10000
Technical Support        1          2000        2000

Subtotal: 12000
GST (18%): 2160
Grand Total: INR 14160

Payment Terms: Net 14 Days
Currency: INR
"""

page.insert_text(
    (60, 70),
    invoice_text,
    fontsize=11,
    fontname="helv",
    lineheight=1.5
)

doc.save("data/sample_invoice.pdf")
doc.close()

print("Sample invoice created successfully!")
