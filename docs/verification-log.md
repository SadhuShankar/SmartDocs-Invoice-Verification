
# SmartDocs – Verification Log

**Candidate:** Shankar Sadhu  
**Project:** Invoice That Almost Got Paid

## 1. Testing Objective

The objective of testing was to verify invoice extraction, OCR processing, validation rules, duplicate detection, and human review before saving invoices.

All test invoices used synthetic data.

## 2. Invoice Testing

| Test ID | Invoice | Scenario | Expected Result | Observed Result |
|---|---|---|---|---|
| T01 | LocalPro Services – LPS-2025-2456 | Valid digital invoice | Extract details and save after review | Successfully extracted and saved |
| T02 | LocalPro Services – LPS-2025-2456 | Upload same invoice again | Detect possible duplicate | Possible duplicate detected |
| T03 | Northstar Office Supplies – NOS-2027-0102 | Different valid invoice | No duplicate match | No duplicate match |
| T04 | Northstar Office Supplies – NOS-2027-0102 | Modified total amount | Flag financial mismatch | Validation warning displayed |
| T05 | Invoice with missing invoice number | Required field missing | Flag for review and prevent saving | Validation warning displayed; not saved |
| T06 | Scanned Northstar Office Supplies invoice | OCR extraction | Extract invoice details from scanned PDF | Processed without reported issues |

## 3. Additional Validation Checks

The following automated test cases were executed:

- Valid invoice data.
- Missing invoice number.
- Invoice total mismatch.
- Line-item calculation mismatch.
- Invalid invoice date.
- Due date earlier than invoice date.
- Duplicate invoice detection.
- Different invoice detection.
- Duplicate amount mismatch.
- Duplicate currency handling.

## 4. Automated Test Results

Test framework: Pytest

Previously reported execution result:

```text
10 passed in 4.64s
```

## 5. Issues Identified and Fixes

| Issue | Resolution |
|---|---|
| Missing required invoice fields | Added validation warnings |
| Invoice total mismatch | Added financial calculation checks |
| Duplicate invoice upload | Added duplicate detection |
| Scanned PDF text extraction | Added OCR fallback using Tesseract |
| Database timestamp compatibility | Added handling for missing recorded_at column |
| Dashboard history display error | Corrected timestamp column selection |

## 6. Limitations Observed

- OCR quality depends on document clarity and scan resolution.
- AI extraction may occasionally return incomplete or uncertain fields.
- Duplicate detection depends on the quality of extracted invoice identifiers.
- A clean validation result cannot establish invoice authenticity.
- Vendor authenticity and purchase order matching are not yet implemented.

## 7. Conclusion

The tests demonstrated that SmartDocs can extract invoice information, identify configured validation issues, detect potential duplicates, and require human review before saving.

The system is designed as a decision-support tool and does not automatically approve or authorize payments.
