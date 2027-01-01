
import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from database import initialize_database, save_invoice
from process_invoice import process_invoice
from validation import validate_invoice
from duplicate_detector import check_duplicate


# ============================================================
# CONFIGURATION
# ============================================================

load_dotenv()

st.set_page_config(
    page_title="SmartDocs | Invoice Operations",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "data" / "invoices.db"

initialize_database()


# ============================================================
# STYLING
# ============================================================




st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

    /* GLOBAL */
    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp,
    [data-testid="stAppViewContainer"] {
        background: #f5f7fb;
    }

    /* SIDEBAR */
    [data-testid="stSidebar"] {
        background: #14243a;
        border-right: 1px solid #243b55;
    }

    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #e8eef7 !important;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        padding: 8px 10px;
        border-radius: 8px;
    }

    /* BRAND */
    .brand-title {
        font-family: 'Manrope', sans-serif;
        font-size: 25px;
        font-weight: 800;
        color: #ffffff !important;
        letter-spacing: -0.7px;
        margin-bottom: 0;
    }

    .brand-subtitle {
        color: #b8c6d8 !important;
        font-size: 12px;
        margin-top: -3px;
        margin-bottom: 22px;
    }

    /* PAGE HEADINGS */
    .page-eyebrow {
        color: #718096 !important;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        font-size: 11px;
        font-weight: 700;
        margin-bottom: 5px;
    }

    .page-title {
        font-family: 'Manrope', sans-serif;
        color: #26364a !important;
        font-size: 31px;
        font-weight: 800;
        letter-spacing: -1px;
        margin: 0;
    }

    .page-description {
        color: #718096 !important;
        font-size: 14px;
        margin-top: 5px;
        margin-bottom: 22px;
    }

    /* METRIC CARDS */
    .metric-card {
        background: #ffffff;
        border: 1px solid #e5eaf1;
        border-radius: 14px;
        padding: 17px 18px;
        min-height: 118px;
        box-shadow: 0 2px 8px rgba(20, 36, 58, 0.035);
    }

    .metric-label {
        color: #718096 !important;
        font-size: 12px;
        font-weight: 600;
        margin-bottom: 8px;
    }

    .metric-value {
        color: #334155 !important;
        font-family: 'Manrope', sans-serif;
        font-size: 29px;
        font-weight: 800;
        line-height: 1.1;
    }

    .metric-note {
        color: #8291a5 !important;
        font-size: 11px;
        margin-top: 7px;
    }

    /* PANELS */
    .panel {
        background: #ffffff;
        border: 1px solid #e5eaf1;
        border-radius: 14px;
        padding: 20px;
        box-shadow: 0 2px 8px rgba(20, 36, 58, 0.025);
        margin-bottom: 14px;
    }

    .panel-title {
        color: #334155 !important;
        font-family: 'Manrope', sans-serif;
        font-size: 16px;
        font-weight: 800;
        margin-bottom: 5px;
    }

    .muted {
        color: #718096 !important;
        font-size: 12px;
    }

    /* MAIN PAGE TEXT */
    [data-testid="stAppViewContainer"] h1,
    [data-testid="stAppViewContainer"] h2,
    [data-testid="stAppViewContainer"] h3 {
        color: #334155;
    }

    [data-testid="stAppViewContainer"] p,
    [data-testid="stAppViewContainer"] li {
        color: #526174;
    }

    /* INPUT FIELDS */
    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input,
    [data-testid="stDateInput"] input,
    [data-testid="stTextArea"] textarea {
        background: #ffffff !important;
        color: #475569 !important;
        border-color: #d5deea !important;
    }

    [data-testid="stTextInput"] label,
    [data-testid="stNumberInput"] label,
    [data-testid="stDateInput"] label,
    [data-testid="stTextArea"] label {
        color: #526174 !important;
    }

    /* DROPDOWNS */
    [data-testid="stSelectbox"] label,
    [data-testid="stMultiSelect"] label {
        color: #526174 !important;
    }

    [data-baseweb="select"] > div {
        background: #ffffff;
        color: #475569;
        border-color: #d5deea;
    }

    [data-baseweb="select"] input {
        color: #475569 !important;
    }

    /* BUTTONS */
    div.stButton > button,
    div.stFormSubmitButton > button {
        border-radius: 9px;
        font-weight: 700;
        min-height: 42px;
    }

    div.stButton > button[kind="primary"],
    div.stFormSubmitButton > button[kind="primary"] {
        background: #2563eb;
        color: #ffffff !important;
        border: none;
    }

    /* FILE UPLOADER */
    [data-testid="stFileUploader"] {
        background: #ffffff;
        border: 1px dashed #a8b8cc;
        border-radius: 12px;
        padding: 10px;
    }

    [data-testid="stFileUploader"] section,
    [data-testid="stFileUploader"] small {
        color: #526174;
    }

    /* CHECKBOX AND RADIO */
    [data-testid="stCheckbox"] label,
    [data-testid="stRadio"] label {
        color: #526174 !important;
    }

    /* DATA TABLE */
    [data-testid="stDataFrame"] {
        border: 1px solid #e5eaf1;
        border-radius: 10px;
        overflow: hidden;
    }

    /* ALERTS */
    [data-testid="stAlert"] {
        border-radius: 10px;
    }

    /* FOOTER */
    #MainMenu {
        visibility: hidden;
    }

    footer {
        visibility: hidden;
    }

    </style>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# SESSION STATE
# ============================================================

DEFAULT_STATE = {
    "invoice_result": None,
    "invoice_filename": None,
    "review_draft": None,
    "saved_invoice_id": None,
}

for key, value in DEFAULT_STATE.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_invoice_history():
    """Read saved invoices from the SQLite database."""
    try:
        if not DATABASE_PATH.exists():
            return pd.DataFrame()

        connection = sqlite3.connect(DATABASE_PATH)

        df = pd.read_sql_query(
            """
            SELECT
                id,
                vendor_name,
                invoice_number,
                total_amount,
                currency,
                recorded_at
            FROM invoices
            ORDER BY id DESC
            """,
            connection,
        )

        connection.close()
        return df

    except Exception as error:
        st.error(f"Could not load invoice history: {error}")
        return pd.DataFrame()


def metric_card(label, value, note=""):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def page_header(eyebrow, title, description):
    st.markdown(
        f"""
        <div class="page-eyebrow">{eyebrow}</div>
        <div class="page-title">{title}</div>
        <div class="page-description">{description}</div>
        """,
        unsafe_allow_html=True,
    )


def display_number(value):
    if value is None or value == "":
        return 0.0
    try:
        return float(value)
    except (ValueError, TypeError):
        return 0.0


def optional_number(value):
    if value is None or str(value).strip() == "":
        return None
    try:
        return float(value)
    except (ValueError, TypeError):
        return None


def create_line_item_dataframe(line_items):
    if not line_items:
        return pd.DataFrame(
            columns=["description", "quantity", "unit_price", "amount"]
        )

    rows = []

    for item in line_items:
        if isinstance(item, dict):
            rows.append({
                "description": item.get("description", ""),
                "quantity": item.get("quantity"),
                "unit_price": item.get("unit_price"),
                "amount": item.get("amount"),
            })
        else:
            rows.append({
                "description": getattr(item, "description", ""),
                "quantity": getattr(item, "quantity", None),
                "unit_price": getattr(item, "unit_price", None),
                "amount": getattr(item, "amount", None),
            })

    return pd.DataFrame(rows)


def dataframe_to_line_items(df):
    items = []

    for _, row in df.iterrows():
        description = str(row.get("description", "")).strip()

        if not description:
            continue

        items.append({
            "description": description,
            "quantity": optional_number(row.get("quantity")),
            "unit_price": optional_number(row.get("unit_price")),
            "amount": optional_number(row.get("amount")),
        })

    return items


def get_field(invoice, field, default=None):
    if isinstance(invoice, dict):
        return invoice.get(field, default)

    return getattr(invoice, field, default)


def invoice_to_dict(invoice):
    if isinstance(invoice, dict):
        return invoice.copy()

    if hasattr(invoice, "model_dump"):
        return invoice.model_dump()

    if hasattr(invoice, "dict"):
        return invoice.dict()

    return dict(invoice)


def show_validation_results(validation_result):
    st.markdown("#### Validation results")

    issues = validation_result.get("issues", [])

    if not issues:
        st.success(
            "No configured validation issues detected. "
            "This does not prove invoice authenticity."
        )
        return

    for issue in issues:
        if isinstance(issue, dict):
            severity = str(issue.get("severity", "MEDIUM")).upper()
            code = issue.get("code", "VALIDATION_ISSUE")
            message = issue.get("message", str(issue))
        else:
            severity = str(getattr(issue, "severity", "MEDIUM")).upper()
            code = getattr(issue, "code", "VALIDATION_ISSUE")
            message = getattr(issue, "message", str(issue))

        if severity == "HIGH":
            st.error(f"**{code}** — {message}")
        elif severity == "LOW":
            st.info(f"**{code}** — {message}")
        else:
            st.warning(f"**{code}** — {message}")

    status = validation_result.get("status", "NEEDS_REVIEW")
    st.caption(f"Validation status: {status}")


def get_currency_amount(invoice):
    amount = get_field(invoice, "total_amount")
    currency = get_field(invoice, "currency", "")

    if amount is None:
        return "Not available"

    try:
        return f"{currency or ''} {float(amount):,.2f}".strip()
    except (ValueError, TypeError):
        return str(amount)

# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:
    st.markdown(
        """
        <div class="brand-title">SmartDocs.</div>
        <div class="brand-subtitle">INVOICE OPERATIONS PLATFORM</div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("---")

    st.caption("WORKSPACE")

    selected_page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Process Invoice",
            "Invoice History",
            "About",
        ],
        label_visibility="collapsed",
    )

    st.markdown("---")

    st.markdown("**Document Intelligence**")
    st.caption("AI-powered invoice extraction and verification")

    st.markdown("---")
    st.caption("Human review required")
    st.caption("SmartDocs does not approve payments.")


# ============================================================
# DASHBOARD
# ============================================================

if selected_page == "Dashboard":

    page_header(
        "OVERVIEW",
        "Invoice Dashboard",
        "Monitor invoice records and manage document verification.",
    )

    history = get_invoice_history()

    total_invoices = len(history)

    if not history.empty:
        latest_vendor = str(history.iloc[0]["vendor_name"] or "Unknown")
        latest_invoice = str(history.iloc[0]["invoice_number"] or "Unknown")
    else:
        latest_vendor = "No records"
        latest_invoice = "No records"

    col1, col2, col3 = st.columns(3)

    with col1:
        metric_card(
            "INVOICES RECORDED",
            total_invoices,
            "Invoices saved in the system",
        )

    with col2:
        metric_card(
            "LATEST VENDOR",
            latest_vendor,
            "Most recently recorded vendor",
        )

    with col3:
        metric_card(
            "LATEST INVOICE",
            latest_invoice,
            "Most recently recorded invoice",
        )

    st.write("")

    left, right = st.columns([1.5, 1])

    with left:
        st.markdown(
            '<div class="panel">',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="panel-title">Recent invoices</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="muted">Your latest saved invoice records</div>',
            unsafe_allow_html=True,
        )

        if history.empty:
            st.info("No invoices have been recorded yet.")
        else:
            display_df = history.head(5).copy()

            display_df = display_df.rename(
                columns={
                    "vendor_name": "Vendor",
                    "invoice_number": "Invoice Number",
                    "total_amount": "Amount",
                    "currency": "Currency",
                    "recorded_at": "Recorded At",
                }
            )

            st.dataframe(
                display_df[
                    [
                        "Vendor",
                        "Invoice Number",
                        "Amount",
                        "Currency",
                        "Recorded At",
                    ]
                ],
                use_container_width=True,
                hide_index=True,
            )

        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown(
            '<div class="panel">',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="panel-title">Verification workflow</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="muted">
            How SmartDocs processes an invoice
            </div>
            <br>
            <b>01. Upload document</b><br>
            <span class="muted">Upload a PDF invoice.</span>
            <br><br>
            <b>02. Extract information</b><br>
            <span class="muted">Read invoice fields using document extraction and AI.</span>
            <br><br>
            <b>03. Validate invoice</b><br>
            <span class="muted">Check configured fields, dates and calculations.</span>
            <br><br>
            <b>04. Check duplicates</b><br>
            <span class="muted">Compare against previously recorded invoices.</span>
            <br><br>
            <b>05. Human review</b><br>
            <span class="muted">A person reviews and records the invoice.</span>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("</div>", unsafe_allow_html=True)

    st.write("")

    st.info(
        "Important: A clean validation result is not proof of invoice "
        "authenticity. SmartDocs supports review; it does not authorize "
        "or execute payments."
    )

# ============================================================
# PROCESS INVOICE
# ============================================================

elif selected_page == "Process Invoice":

    page_header(
        "DOCUMENT PROCESSING",
        "Process Invoice",
        "Upload an invoice, extract its details and review validation results.",
    )

    st.markdown(
        '<div class="panel">',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="panel-title">Upload invoice document</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="muted">Supported format: PDF · Maximum file size: 10 MB</div>',
        unsafe_allow_html=True,
    )

    uploaded_file = st.file_uploader(
        "Choose an invoice PDF",
        type=["pdf"],
        key="invoice_uploader",
    )

    if uploaded_file:
        st.caption(f"Selected file: {uploaded_file.name}")

    process_clicked = st.button(
        "Extract and analyse invoice",
        type="primary",
        disabled=uploaded_file is None,
        use_container_width=True,
    )

    st.markdown("</div>", unsafe_allow_html=True)

    if process_clicked and uploaded_file:

        if uploaded_file.size > 10 * 1024 * 1024:
            st.error("File exceeds the 10 MB limit.")

        else:
            try:
                with st.spinner(
                    "Reading document and extracting invoice details..."
                ):
                    result = process_invoice(uploaded_file.getvalue())

                st.session_state.invoice_result = result
                st.session_state.invoice_filename = uploaded_file.name
                st.session_state.review_draft = None
                st.session_state.saved_invoice_id = None

                st.success("Invoice extraction completed.")

            except Exception as error:
                st.error(f"Could not process invoice: {error}")

    result = st.session_state.invoice_result

    if result is not None:

        invoice = get_field(result, "invoice", result)
        invoice_data = invoice_to_dict(invoice)

        validation_result = get_field(result, "validation", None)

        if validation_result is None:
            validation_result = validate_invoice(invoice_data)

        if hasattr(validation_result, "model_dump"):
            validation_result = validation_result.model_dump()
        elif hasattr(validation_result, "dict"):
            validation_result = validation_result.dict()

        duplicate_result = check_duplicate(invoice_data)

        if hasattr(duplicate_result, "model_dump"):
            duplicate_result = duplicate_result.model_dump()
        elif hasattr(duplicate_result, "dict"):
            duplicate_result = duplicate_result.dict()

        st.divider()

        page_header(
            "ANALYSIS RESULTS",
            "Extraction Summary",
            f"Results for {st.session_state.invoice_filename}",
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Vendor",
                str(get_field(invoice, "vendor_name", None) or "Unknown"),
            )

        with col2:
            st.metric(
                "Invoice Number",
                str(get_field(invoice, "invoice_number", None) or "Missing"),
            )

        with col3:
            st.metric(
                "Total Amount",
                get_currency_amount(invoice),
            )

        st.markdown("### Validation")

        show_validation_results(validation_result)

        st.markdown("### Duplicate screening")

        duplicate_status = duplicate_result.get(
            "status",
            "UNKNOWN",
        )

        duplicate_message = duplicate_result.get(
            "message",
            duplicate_status,
        )

        if duplicate_status == "NO_MATCH":
            st.success(f"{duplicate_status}: {duplicate_message}")
        elif duplicate_status == "POSSIBLE_DUPLICATE":
            st.error(f"{duplicate_status}: {duplicate_message}")
        else:
            st.warning(f"{duplicate_status}: {duplicate_message}")

        with st.expander("View extracted invoice details", expanded=True):

            detail_columns = st.columns(2)

            fields = [
                ("Vendor", "vendor_name"),
                ("Invoice Number", "invoice_number"),
                ("Invoice Date", "invoice_date"),
                ("Due Date", "due_date"),
                ("Currency", "currency"),
                ("Subtotal", "subtotal"),
                ("Discount", "discount_amount"),
                ("Tax Rate", "tax_rate"),
                ("Tax Amount", "tax_amount"),
                ("Shipping", "shipping_amount"),
                ("Total Amount", "total_amount"),
                ("Payment Terms", "payment_terms"),
            ]

            for index, (label, field) in enumerate(fields):
                with detail_columns[index % 2]:
                    value = get_field(invoice, field)

                    st.markdown(f"**{label}**")
                    st.write(
                        "Not available" if value is None else str(value)
                    )

            st.markdown("**Line items**")

            line_items = get_field(invoice, "line_items", []) or []

            if line_items:
                st.dataframe(
                    create_line_item_dataframe(line_items),
                    use_container_width=True,
                    hide_index=True,
                )
            else:
                st.info("No line items were extracted.")

            notes = get_field(invoice, "extraction_notes", None)

            if notes:
                st.markdown("**Extraction notes**")
                st.write(notes)

        with st.expander("Technical processing information"):

            st.write("**Source file:**", st.session_state.invoice_filename)

            methods = get_field(result, "methods", None)

            if methods:
                st.write("**Extraction methods:**", methods)

            confidence = get_field(result, "ocr_confidence", None)

            if confidence is not None:
                st.write("**OCR confidence:**", confidence)

        st.divider()

        st.markdown("### Human review")

        st.warning(
            "Review all extracted values against the original invoice. "
            "Do not treat AI extraction or validation as proof of authenticity."
        )

        if st.session_state.saved_invoice_id is not None:
            st.success(
                f"Invoice recorded successfully. "
                f"Record ID: {st.session_state.saved_invoice_id}"
            )

        else:

            with st.form("human_review_form"):

                st.markdown("#### Correct invoice details")

                col1, col2 = st.columns(2)

                with col1:
                    reviewed_vendor = st.text_input(
                        "Vendor name",
                        value=str(
                            get_field(invoice, "vendor_name", "") or ""
                        ),
                    )

                    reviewed_number = st.text_input(
                        "Invoice number",
                        value=str(
                            get_field(invoice, "invoice_number", "") or ""
                        ),
                    )

                    reviewed_date = st.text_input(
                        "Invoice date",
                        value=str(
                            get_field(invoice, "invoice_date", "") or ""
                        ),
                        help="Use YYYY-MM-DD format.",
                    )

                    reviewed_due_date = st.text_input(
                        "Due date",
                        value=str(
                            get_field(invoice, "due_date", "") or ""
                        ),
                        help="Use YYYY-MM-DD format.",
                    )

                    reviewed_currency = st.text_input(
                        "Currency",
                        value=str(
                            get_field(invoice, "currency", "") or ""
                        ),
                    )

                with col2:
                    reviewed_subtotal = st.text_input(
                        "Subtotal",
                        value=str(
                            get_field(invoice, "subtotal", "") or ""
                        ),
                    )

                    reviewed_discount = st.text_input(
                        "Discount amount",
                        value=str(
                            get_field(invoice, "discount_amount", "") or ""
                        ),
                    )

                    reviewed_tax_rate = st.text_input(
                        "Tax rate (%)",
                        value=str(
                            get_field(invoice, "tax_rate", "") or ""
                        ),
                    )

                    reviewed_tax = st.text_input(
                        "Tax amount",
                        value=str(
                            get_field(invoice, "tax_amount", "") or ""
                        ),
                    )

                    reviewed_shipping = st.text_input(
                        "Shipping amount",
                        value=str(
                            get_field(invoice, "shipping_amount", "") or ""
                        ),
                    )

                    reviewed_total = st.text_input(
                        "Total amount",
                        value=str(
                            get_field(invoice, "total_amount", "") or ""
                        ),
                    )

                st.markdown("#### Review line items")

                original_items = get_field(invoice, "line_items", []) or []

                line_item_df = create_line_item_dataframe(original_items)

                edited_items_df = st.data_editor(
                    line_item_df,
                    num_rows="dynamic",
                    use_container_width=True,
                    key="review_line_items",
                )

                review_confirmed = st.checkbox(
                    "I have reviewed the invoice against the original document.",
                    key="review_confirmation",
                )

                save_clicked = st.form_submit_button(
                    "Validate and record invoice",
                    type="primary",
                    use_container_width=True,
                )

                if save_clicked:

                    if not review_confirmed:
                        st.error(
                            "Please confirm that you reviewed the original invoice."
                        )

                    else:
                        try:
                            corrected_invoice = invoice_data.copy()

                            corrected_invoice.update({
                                "vendor_name": reviewed_vendor.strip() or None,
                                "invoice_number": reviewed_number.strip() or None,
                                "invoice_date": reviewed_date.strip() or None,
                                "due_date": reviewed_due_date.strip() or None,
                                "currency": reviewed_currency.strip() or None,
                                "subtotal": optional_number(reviewed_subtotal),
                                "discount_amount": optional_number(reviewed_discount),
                                "tax_rate": optional_number(reviewed_tax_rate),
                                "tax_amount": optional_number(reviewed_tax),
                                "shipping_amount": optional_number(reviewed_shipping),
                                "total_amount": optional_number(reviewed_total),
                                "line_items": dataframe_to_line_items(
                                    edited_items_df
                                ),
                            })

                            corrected_validation = validate_invoice(
                                corrected_invoice
                            )

                            if hasattr(corrected_validation, "model_dump"):
                                corrected_validation = (
                                    corrected_validation.model_dump()
                                )
                            elif hasattr(corrected_validation, "dict"):
                                corrected_validation = (
                                    corrected_validation.dict()
                                )

                            corrected_duplicate = check_duplicate(
                                corrected_invoice
                            )

                            if hasattr(corrected_duplicate, "model_dump"):
                                corrected_duplicate = (
                                    corrected_duplicate.model_dump()
                                )
                            elif hasattr(corrected_duplicate, "dict"):
                                corrected_duplicate = (
                                    corrected_duplicate.dict()
                                )

                            corrected_issues = corrected_validation.get(
                                "issues", []
                            )

                            corrected_status = corrected_validation.get(
                                "status", "NEEDS_REVIEW"
                            )

                            if corrected_issues or corrected_status != "NO_CONFIGURED_ISSUES":
                                st.error(
                                    "Invoice cannot be recorded because "
                                    "validation issues remain."
                                )

                                show_validation_results(corrected_validation)

                            elif corrected_duplicate.get("status") != "NO_MATCH":
                                st.error(
                                    "Invoice cannot be recorded because "
                                    "duplicate screening requires further review."
                                )

                                st.warning(
                                    corrected_duplicate.get(
                                        "message",
                                        corrected_duplicate.get("status"),
                                    )
                                )

                            else:
                                saved_id = save_invoice(corrected_invoice)

                                st.session_state.saved_invoice_id = saved_id

                                st.success(
                                    f"Invoice recorded successfully. "
                                    f"Record ID: {saved_id}"
                                )

                                st.rerun()

                        except Exception as error:
                            st.error(f"Could not record invoice: {error}")

# ============================================================
# INVOICE HISTORY
# ============================================================

elif selected_page == "Invoice History":

    page_header(
        "RECORD MANAGEMENT",
        "Invoice History",
        "Search, review and export previously recorded invoices.",
    )

    history = get_invoice_history()

    if history.empty:
        st.info("No invoices have been recorded yet.")

    else:
        st.markdown(
            '<div class="panel-title">Saved invoice records</div>',
            unsafe_allow_html=True,
        )

        search_term = st.text_input(
            "Search invoices",
            placeholder="Search by vendor or invoice number...",
        )

        filtered_history = history.copy()

        if search_term.strip():
            mask = (
                filtered_history["vendor_name"]
                .fillna("")
                .astype(str)
                .str.contains(search_term, case=False, na=False)
                |
                filtered_history["invoice_number"]
                .fillna("")
                .astype(str)
                .str.contains(search_term, case=False, na=False)
            )

            filtered_history = filtered_history[mask]

        st.caption(
            f"Showing {len(filtered_history)} of {len(history)} recorded invoices"
        )

        display_history = filtered_history.rename(
            columns={
                "id": "Record ID",
                "vendor_name": "Vendor",
                "invoice_number": "Invoice Number",
                "total_amount": "Total Amount",
                "currency": "Currency",
                "recorded_at": "Recorded At",
            }
        )

        st.dataframe(
            display_history,
            use_container_width=True,
            hide_index=True,
        )

        csv_data = filtered_history.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="Download CSV",
            data=csv_data,
            file_name="smartdocs_invoice_history.csv",
            mime="text/csv",
            type="primary",
        )


# ============================================================
# ABOUT PAGE
# ============================================================

elif selected_page == "About":

    page_header(
        "PLATFORM INFORMATION",
        "About SmartDocs",
        "An invoice document extraction and verification support system.",
    )

    st.markdown(
        """
        <div class="panel">
            <div class="panel-title">What is SmartDocs?</div>
            <p class="muted">
            SmartDocs helps process invoice documents by extracting
            important information, checking configured validation rules,
            identifying potential duplicates and supporting human review.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Core capabilities")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            """
            <div class="panel">
                <div class="panel-title">Document extraction</div>
                <p class="muted">
                Extract vendor details, invoice numbers, dates,
                amounts and line items from PDF documents.
                </p>
            </div>
            <div class="panel">
                <div class="panel-title">Validation checks</div>
                <p class="muted">
                Check required fields, dates, line-item calculations
                and invoice totals.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            """
            <div class="panel">
                <div class="panel-title">Duplicate screening</div>
                <p class="muted">
                Compare invoice identity and amounts against
                previously recorded invoices.
                </p>
            </div>
            <div class="panel">
                <div class="panel-title">Human review</div>
                <p class="muted">
                Allow a reviewer to correct extracted information
                before recording an invoice.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("### Technology stack")

    st.markdown(
        """
        - **Frontend:** Streamlit
        - **Backend:** Python
        - **AI extraction:** Google Gemini API
        - **OCR:** Tesseract OCR
        - **PDF processing:** PyMuPDF
        - **Database:** SQLite
        - **Data processing:** Pandas
        """
    )

    st.warning(
        "SmartDocs is a decision-support tool. It does not establish "
        "invoice authenticity, approve payments or execute transactions."
    )

    st.caption("SmartDocs | Invoice Operations Platform")
