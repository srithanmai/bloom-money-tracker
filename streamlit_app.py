
import os
import re
from datetime import date
from pathlib import Path

from dotenv import load_dotenv
from supabase import create_client

import pandas as pd
import plotly.express as px
import streamlit as st

# ==================================================
# 1. APP SETTINGS
# ==================================================

APP_DIR = Path(__file__).parent

st.set_page_config(
    page_title="Bloom | Money Tracker",
    page_icon="🌷",
    layout="wide",
)

CATEGORIES = [
    "Rent & utilities",
    "Groceries",
    "Eating out",
    "Transportation",
    "Phone & subscriptions",
    "Personal care",
    "Shopping & clothing",
    "University",
    "Health & pharmacy",
    "Entertainment",
    "Loan repayment",
    "Savings",
    "Miscellaneous",
]

EXPENSE_TYPES = ["Expense", "Income"]

PAYMENT_METHODS = [
    "Cash",
    "Debit card",
    "Credit card",
    "Bank transfer",
    "PayPal",
    "Other",
]


# ==================================================
# 2. BLOOM DESIGN THEME
# ==================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');

/* Force the browser and Streamlit/BaseWeb widgets to use light native controls. */
html, body, :root, [data-testid="stAppViewContainer"], [data-testid="stApp"] {
    color-scheme: light !important;
    background-color: #FFF9F5 !important;
    --background-color: #FFF9F5 !important;
    --secondary-background-color: #FFFFFF !important;
    --text-color: #302536 !important;
    --primary-color: #76517E !important;
}

:root {
    --background: #FFF9F5;
    --surface: #FFFFFF;
    --text: #302536;
    --heading: #49334F;
    --muted: #66536B;
    --accent: #76517E;
    --accent-hover: #5D3E65;
    --border: #DCCDDD;
}

/* Global */

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif !important;
    color: var(--text) !important;
}

.stApp {
    background: var(--background);
    color: var(--text);
}

/* Headings */

h1, h2, h3, h4 {
    font-family: 'Playfair Display', serif !important;
    color: var(--heading) !important;
}

/* General text */

p, li, label {
    color: var(--text);
}

/* Sidebar */

[data-testid="stSidebar"] {
    background: #EDE4F0;
    border-right: 1px solid #DCCDDD;
}

[data-testid="stSidebar"] * {
    color: #302536 !important;
}

/* Metric cards */

[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #DCCDDD;
    padding: 20px;
    border-radius: 16px;
    box-shadow: 0 4px 12px rgba(60, 35, 65, 0.06);
}

[data-testid="stMetricLabel"] {
    color: #66536B !important;
}

[data-testid="stMetricValue"] {
    color: #49334F !important;
    font-weight: 700;
}

/* Buttons — soft pastel surfaces with strong, readable lettering */

div.stButton > button,
div.stDownloadButton > button,
div.stFormSubmitButton > button,
button[kind="primary"],
button[kind="secondary"] {
    background: #F1EAF4 !important;
    color: #49334F !important;
    border: 1px solid #D8C8DF !important;
    border-radius: 11px !important;
    font-weight: 700 !important;
    letter-spacing: 0.1px;
    padding: 10px 18px !important;
    box-shadow: 0 2px 5px rgba(73, 51, 79, 0.06) !important;
    transition: background 0.18s ease, border-color 0.18s ease, box-shadow 0.18s ease;
}

div.stButton > button:hover,
div.stDownloadButton > button:hover,
div.stFormSubmitButton > button:hover,
button[kind="primary"]:hover,
button[kind="secondary"]:hover {
    background: #E8DCEC !important;
    color: #3F2B46 !important;
    border-color: #CBB7D2 !important;
    box-shadow: 0 3px 8px rgba(73, 51, 79, 0.10) !important;
}

div.stButton > button:focus,
div.stDownloadButton > button:focus,
div.stFormSubmitButton > button:focus {
    outline: 2px solid #B99BC4 !important;
    outline-offset: 2px !important;
}

/* Calendar/date-picker navigation controls */
[data-baseweb="calendar"] button,
[data-baseweb="datepicker"] button {
    color: #49334F !important;
    font-weight: 700 !important;
}

/* Forms */

div[data-testid="stForm"] {
    background: #FFFFFF;
    padding: 20px;
    border-radius: 16px;
    border: 1px solid #DCCDDD;
}

/* Input fields */

.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea {
    background: #FFFFFF !important;
    color: #302536 !important;
    border: 1px solid #BCAABE !important;
    border-radius: 8px;
}

/* Select boxes */

.stSelectbox [data-baseweb="select"] > div,
.stMultiSelect [data-baseweb="select"] > div {
    background: #FFFFFF !important;
    color: #302536 !important;
    border-color: #BCAABE !important;
}

/* Dropdown menus: keep the full menu surface pale and every option readable.
   Streamlit/BaseWeb renders the menu in a portal, so target the portal layers too. */
[data-baseweb="popover"],
[data-baseweb="popover"] > div,
[data-baseweb="popover"] [data-baseweb="menu"],
[data-baseweb="menu"],
[role="listbox"] {
    background: #FFFEFF !important;
    border: 1px solid #E5D9E8 !important;
    border-radius: 10px !important;
    box-shadow: 0 8px 22px rgba(73, 51, 79, 0.10) !important;
}

[data-baseweb="popover"] *,
[data-baseweb="menu"] *,
[role="listbox"] *,
[role="option"] {
    color: #302536 !important;
    opacity: 1 !important;
}

[role="option"] {
    background: #FFFEFF !important;
    padding-top: 9px !important;
    padding-bottom: 9px !important;
}

[role="option"]:hover,
[role="option"][aria-selected="true"],
[role="option"][data-highlighted="true"] {
    background: #F3EDF5 !important;
    color: #302536 !important;
}

/* BaseWeb sometimes paints the highlighted row on an inner wrapper. */
[role="option"] [data-testid],
[role="option"] > div {
    background: transparent !important;
    color: #302536 !important;
}

/* Tables */

[data-testid="stDataFrame"] {
    background: #FFFFFF;
    border: 1px solid #DCCDDD;
    border-radius: 10px;
}

/* Tabs */

button[data-baseweb="tab"] {
    color: #49334F !important;
    font-weight: 600;
}

button[data-baseweb="tab"][aria-selected="true"] {
    color: #76517E !important;
    border-bottom-color: #76517E !important;
}

/* Alerts */

[data-testid="stAlert"] {
    background: #F1EAF4;
    border: 1px solid #D8C8DF;
    border-radius: 12px;
}

[data-testid="stAlert"] p {
    color: #302536 !important;
}

/* Captions */

[data-testid="stCaptionContainer"] {
    color: #66536B !important;
}

/* Dividers */

hr {
    border-color: #DED2E0 !important;
}

/* Progress bar */

.stProgress > div > div > div {
    background-color: #76517E !important;
}

/* Radio buttons and checkboxes */

.stRadio label,
.stCheckbox label {
    color: #302536 !important;
}

/* Remove hard-to-read default blue accents from Streamlit controls */
:root {
    --primary-color: #76517E;
}

/* Focused text fields and dropdowns */
.stTextInput input:focus,
.stNumberInput input:focus,
.stDateInput input:focus,
.stTextArea textarea:focus,
div[data-baseweb="select"] > div:focus-within {
    border-color: #76517E !important;
    box-shadow: 0 0 0 1px #76517E !important;
}

/* Selected dropdown and multiselect values */
[data-baseweb="tag"] {
    background-color: #EDE4F0 !important;
    border: 1px solid #BCAABE !important;
}
[data-baseweb="tag"] *,
[data-baseweb="tag"] span {
    color: #302536 !important;
}

/* Dropdown option hover/selection */
[role="option"] {
    color: #302536 !important;
}
[role="option"][aria-selected="true"],
[role="option"]:hover {
    background-color: #F1EAF4 !important;
    color: #302536 !important;
}

/* Links and interactive labels */
a, a:visited {
    color: #684574 !important;
}
a:hover {
    color: #49334F !important;
}

/* Keep checkbox/radio selected indicators in Bloom purple */
.stCheckbox input,
.stRadio input {
    accent-color: #76517E !important;
}

/* Footer */

footer {
    visibility: hidden;
}



/* Strong light-theme override for Streamlit's portalled selectbox menu.
   The menu is rendered outside the selectbox, so target its actual list layers. */
html body div[data-baseweb="popover"],
html body div[data-baseweb="popover"] > div,
html body div[data-baseweb="popover"] [data-baseweb="menu"],
html body div[data-baseweb="popover"] ul,
html body div[data-baseweb="popover"] [role="listbox"],
html body div[data-baseweb="menu"],
html body ul[role="listbox"] {
    background: #FFFEFF !important;
    background-color: #FFFEFF !important;
    color: #302536 !important;
    color-scheme: light !important;
    border-color: #E5D9E8 !important;
}

html body div[data-baseweb="popover"] li,
html body div[data-baseweb="popover"] [role="option"],
html body div[data-baseweb="menu"] li,
html body [role="listbox"] [role="option"] {
    background: #FFFEFF !important;
    background-color: #FFFEFF !important;
    color: #302536 !important;
    opacity: 1 !important;
}

html body div[data-baseweb="popover"] li *,
html body div[data-baseweb="popover"] [role="option"] *,
html body div[data-baseweb="menu"] li *,
html body [role="listbox"] [role="option"] * {
    color: #302536 !important;
    opacity: 1 !important;
}

html body div[data-baseweb="popover"] li:hover,
html body div[data-baseweb="popover"] [role="option"]:hover,
html body div[data-baseweb="popover"] [role="option"][aria-selected="true"],
html body div[data-baseweb="popover"] [role="option"][data-highlighted="true"],
html body div[data-baseweb="menu"] li:hover,
html body [role="listbox"] [role="option"]:hover {
    background: #F1EAF4 !important;
    background-color: #F1EAF4 !important;
    color: #302536 !important;
}

/* Bloom date input and calendar popup: force a light surface in dark-mode browsers. */
html body div[data-testid="stDateInput"] input,
html body .stDateInput input,
html body div[data-testid="stDateInput"] [data-baseweb="input"] {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
    color: #302536 !important;
    -webkit-text-fill-color: #302536 !important;
    color-scheme: light !important;
    border-color: #BCAABE !important;
}

html body [data-baseweb="popover"] [data-baseweb="calendar"],
html body [data-baseweb="calendar"],
html body [data-baseweb="datepicker"],
html body [data-baseweb="datepicker"] *,
html body [data-baseweb="calendar"] *,
html body [data-baseweb="datepicker"] [data-baseweb="calendar"],
html body [data-baseweb="calendar"] > div {
    background: #FFFEFF !important;
    background-color: #FFFEFF !important;
    color: #302536 !important;
    color-scheme: light !important;
    border-color: #E5D9E8 !important;
}

html body [data-baseweb="calendar"] *,
html body [data-baseweb="datepicker"] * {
    color: #302536 !important;
    opacity: 1 !important;
}

/* Weekday labels and ordinary calendar days */
html body [data-baseweb="calendar"] [role="columnheader"],
html body [data-baseweb="calendar"] [role="gridcell"],
html body [data-baseweb="calendar"] [role="gridcell"] button,
html body [data-baseweb="calendar"] button:not([aria-selected="true"]):not(:hover) {
    background-color: transparent !important;
    color: #49334F !important;
}

/* Dates outside the displayed month remain visible but muted. */
html body [data-baseweb="calendar"] button[disabled],
html body [data-baseweb="calendar"] [aria-disabled="true"] {
    color: #A99EAC !important;
    opacity: 1 !important;
}

/* Calendar navigation and month/year controls */
html body [data-baseweb="calendar"] button,
html body [data-baseweb="datepicker"] button {
    color: #49334F !important;
    background-color: transparent !important;
    border-radius: 8px !important;
}

html body [data-baseweb="calendar"] button:hover,
html body [data-baseweb="datepicker"] button:hover {
    background: #F1EAF4 !important;
    background-color: #F1EAF4 !important;
    color: #49334F !important;
}

/* Selected date: keep a clear rose accent with white lettering. */
html body [data-baseweb="calendar"] button[aria-selected="true"],
html body [data-baseweb="calendar"] [aria-selected="true"] button,
html body [data-baseweb="calendar"] [aria-pressed="true"] {
    background: #C7465B !important;
    background-color: #C7465B !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    border-radius: 9px !important;
}


/* Mobile-friendly layout */
@media (max-width: 700px) {
  section.main > div { padding-left: 0.8rem !important; padding-right: 0.8rem !important; }
  [data-testid="stMetric"] { padding: 12px !important; }
  h1 { font-size: 2rem !important; }
  div[data-testid="stForm"] { padding: 12px !important; }
}
</style>
""", unsafe_allow_html=True)


# ==================================================
# 3. SUPABASE AUTHENTICATION AND DATABASE
# ==================================================

load_dotenv(APP_DIR / ".env")

SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")

if not SUPABASE_URL or not SUPABASE_KEY:
    st.error("Supabase settings are missing. Please check the .env file.")
    st.stop()


def make_supabase_client():
    return create_client(SUPABASE_URL, SUPABASE_KEY)


def show_auth_screen():
    st.title("🌷 Welcome to Bloom")
    st.caption("Your personal money space, wherever you are.")
    login_tab, signup_tab = st.tabs(["Log in", "Create account"])

    with login_tab:
        with st.form("bloom_login_form"):
            email = st.text_input("Email address", key="login_email")
            password = st.text_input("Password", type="password", key="login_password")
            submitted = st.form_submit_button("Log in", use_container_width=True)
        if submitted:
            if not email.strip() or not password:
                st.error("Enter your email address and password.")
            else:
                try:
                    client = make_supabase_client()
                    result = client.auth.sign_in_with_password({"email": email.strip(), "password": password})
                    if result.session and result.user:
                        st.session_state["bloom_access_token"] = result.session.access_token
                        st.session_state["bloom_refresh_token"] = result.session.refresh_token
                        st.session_state["bloom_user_id"] = result.user.id
                        st.session_state["bloom_supabase_client"] = client
                        st.rerun()
                    else:
                        st.error("Login did not return a session. Please try again.")
                except Exception as exc:
                    st.error("Login failed. Check your email and password, then try again.")
                    st.caption(str(exc))

    with signup_tab:
        with st.form("bloom_signup_form"):
            new_email = st.text_input("Email address", key="signup_email")
            new_password = st.text_input("Create a password", type="password", key="signup_password")
            confirm_password = st.text_input("Confirm password", type="password")
            accepted = st.form_submit_button("Create my private account", use_container_width=True)
        if accepted:
            if not new_email.strip() or not new_password:
                st.error("Enter an email address and password.")
            elif len(new_password) < 8:
                st.error("Use a password with at least 8 characters.")
            elif new_password != confirm_password:
                st.error("The passwords do not match.")
            else:
                try:
                    client = make_supabase_client()
                    result = client.auth.sign_up({"email": new_email.strip(), "password": new_password})

                    # Detect an email that is already registered.
                    if result.user and not result.user.identities:
                        st.error("This email is already registered. Please use the Log in tab instead.")
                    elif result.session and result.user:
                        st.session_state["bloom_access_token"] = result.session.access_token
                        st.session_state["bloom_refresh_token"] = result.session.refresh_token
                        st.session_state["bloom_user_id"] = result.user.id
                        st.session_state["bloom_supabase_client"] = client
                        st.rerun()
                    else:
                        st.success("Account created. Check your email to confirm it, then return here and log in.")
                except Exception as exc:
                    error_message = str(exc).lower()
                    if ("already registered" in error_message
                            or "already been registered" in error_message
                            or "user exists" in error_message):
                        st.error("This email is already registered. Please use the Log in tab instead.")
                    else:
                        st.error("We could not create the account. Please check the email and try again.")
                        st.caption(str(exc))


if "bloom_access_token" not in st.session_state or "bloom_refresh_token" not in st.session_state:
    show_auth_screen()
    st.stop()

try:
    supabase = st.session_state.get("bloom_supabase_client")
    if supabase is None:
        supabase = make_supabase_client()
        st.session_state["bloom_supabase_client"] = supabase
    auth_result = supabase.auth.set_session(
        st.session_state["bloom_access_token"],
        st.session_state["bloom_refresh_token"],
    )
    if auth_result.session:
        st.session_state["bloom_access_token"] = auth_result.session.access_token
        st.session_state["bloom_refresh_token"] = auth_result.session.refresh_token
        st.session_state["bloom_user_id"] = auth_result.user.id if auth_result.user else st.session_state.get("bloom_user_id")
    CURRENT_USER_ID = auth_result.user.id if auth_result.user else st.session_state["bloom_user_id"]
    st.session_state["bloom_user_id"] = CURRENT_USER_ID
    # Currency preference is stored in this user's Supabase Auth metadata.
    current_user_metadata = (
        auth_result.user.user_metadata
        if auth_result.user and auth_result.user.user_metadata
        else {}
    )
    saved_currency = current_user_metadata.get("bloom_currency", "EUR")
    if saved_currency not in {"EUR", "USD", "INR", "GBP", "CHF", "CAD", "AUD", "JPY"}:
        saved_currency = "EUR"
    st.session_state["bloom_currency"] = saved_currency
except Exception:
    for key in ["bloom_access_token", "bloom_refresh_token", "bloom_user_id", "bloom_supabase_client"]:
        st.session_state.pop(key, None)
    st.warning("Your session expired. Please log in again.")
    show_auth_screen()
    st.stop()


class CloudCursor:
    def __init__(self, rows=None, lastrowid=None):
        self.rows = rows or []
        self.lastrowid = lastrowid

    def fetchall(self):
        return self.rows


class CloudConnection:
    """Small compatibility layer for the existing Bloom screens.

    Every query uses the signed-in Supabase session. Row-level security is
    enforced by Supabase, and every new row is tagged with the current user.
    """
    def __init__(self, client, user_id):
        self.client = client
        self.user_id = user_id

    @staticmethod
    def _split_values(text):
        return [part.strip() for part in text.split(",")]

    @staticmethod
    def _literal_or_param(token, params, index):
        if token == "?":
            value = params[index]
            return value, index + 1
        if token.startswith("'") and token.endswith("'"):
            return token[1:-1].replace("''", "'"), index
        if token.upper() == "NULL":
            return None, index
        if token.upper() in ("TRUE", "FALSE"):
            return token.upper() == "TRUE", index
        try:
            return float(token) if "." in token else int(token), index
        except ValueError:
            raise ValueError(f"Unsupported SQL value in Bloom cloud adapter: {token}")

    def _insert_from_sql(self, sql, params):
        match = re.search(r"INSERT\s+INTO\s+(\w+)\s*\((.*?)\)\s*VALUES\s*\((.*?)\)", sql, re.I | re.S)
        if not match:
            raise ValueError("Unsupported insert statement in Bloom cloud adapter.")
        table, cols_text, vals_text = match.groups()
        columns = self._split_values(cols_text)
        tokens = self._split_values(vals_text)
        payload, p_index = {}, 0
        for column, token in zip(columns, tokens):
            value, p_index = self._literal_or_param(token, params, p_index)
            payload[column] = value
        payload["user_id"] = self.user_id
        result = self.client.table(table).insert(payload).select("id").execute()
        row_id = result.data[0].get("id") if result.data else None
        return CloudCursor(lastrowid=row_id)

    def execute(self, sql, params=()):
        clean = " ".join(sql.strip().split())
        upper = clean.upper()
        params = tuple(params or ())

        if upper.startswith("INSERT INTO "):
            return self._insert_from_sql(clean, params)

        if upper.startswith("SELECT CATEGORY, AMOUNT FROM BUDGETS"):
            data = self.client.table("budgets").select("category,amount").eq("month", params[0]).order("category").execute().data
            return CloudCursor([(r["category"], r["amount"]) for r in data])

        if upper.startswith("SELECT ITEM_NAME, QUANTITY, UNIT, ITEM_AMOUNT FROM GROCERY_ITEMS"):
            data = self.client.table("grocery_items").select("item_name,quantity,unit,item_amount").eq("txn_id", int(params[0])).order("id").execute().data
            return CloudCursor([tuple(r.get(k) for k in ["item_name", "quantity", "unit", "item_amount"]) for r in data])

        if upper.startswith("UPDATE TRANSACTIONS SET TXN_DATE=?, CATEGORY=?, DESCRIPTION=?,"):
            names = ["txn_date", "category", "description", "merchant", "amount", "payment_method", "gross_amount", "deductions", "income_source", "income_status", "expected_date", "is_recurring"]
            payload = dict(zip(names, params[:12]))
            self.client.table("transactions").update(payload).eq("id", int(params[12])).eq("txn_type", "Income").eq("user_id", self.user_id).execute()
            return CloudCursor()

        if upper.startswith("UPDATE COMMITMENTS SET SAVED_AMOUNT = ?, STATUS = ?"):
            self.client.table("commitments").update({"saved_amount": params[0], "status": params[1]}).eq("id", int(params[2])).eq("user_id", self.user_id).execute()
            return CloudCursor()

        if upper.startswith("UPDATE TRANSACTIONS SET TXN_DATE = ?, TXN_TYPE = ?, CATEGORY = ?, DESCRIPTION = ?, MERCHANT = ?, AMOUNT = ?, PAYMENT_METHOD = ?"):
            names = ["txn_date", "txn_type", "category", "description", "merchant", "amount", "payment_method"]
            payload = dict(zip(names, params[:7]))
            self.client.table("transactions").update(payload).eq("id", int(params[7])).eq("user_id", self.user_id).execute()
            return CloudCursor()

        if upper.startswith("DELETE FROM GROCERY_ITEMS WHERE TXN_ID = ?"):
            self.client.table("grocery_items").delete().eq("txn_id", int(params[0])).eq("user_id", self.user_id).execute()
            return CloudCursor()

        if upper.startswith("DELETE FROM TRANSACTIONS WHERE ID = ? AND TXN_TYPE='INCOME'") or upper.startswith("DELETE FROM TRANSACTIONS WHERE ID=? AND TXN_TYPE='INCOME'"):
            self.client.table("transactions").delete().eq("id", int(params[0])).eq("txn_type", "Income").eq("user_id", self.user_id).execute()
            return CloudCursor()

        if upper.startswith("DELETE FROM TRANSACTIONS WHERE ID = ?"):
            self.client.table("transactions").delete().eq("id", int(params[0])).eq("user_id", self.user_id).execute()
            return CloudCursor()

        if upper.startswith("DELETE FROM COMMITMENTS WHERE ID = ?"):
            self.client.table("commitments").delete().eq("id", int(params[0])).eq("user_id", self.user_id).execute()
            return CloudCursor()

        if upper.startswith("INSERT INTO BUDGETS"):
            payload = {"month": params[0], "category": params[1], "amount": params[2], "user_id": self.user_id}
            self.client.table("budgets").upsert(payload, on_conflict="user_id,month,category").execute()
            return CloudCursor()

        raise ValueError("Bloom cloud adapter received an unsupported database operation: " + clean[:180])

    def executemany(self, sql, rows):
        match = re.search(r"INSERT\s+INTO\s+(\w+)\s*\((.*?)\)\s*VALUES\s*\((.*?)\)", sql, re.I | re.S)
        if not match:
            raise ValueError("Unsupported bulk insert statement.")
        table, cols_text, _ = match.groups()
        columns = self._split_values(cols_text)
        payloads = []
        for row in rows:
            item = dict(zip(columns, row))
            item["user_id"] = self.user_id
            payloads.append(item)
        if payloads:
            self.client.table(table).insert(payloads).execute()
        return CloudCursor()

    def commit(self):
        # Supabase writes are committed by each API request.
        return None

    def select_all(self, table, order_column):
        return self.client.table(table).select("*").eq("user_id", self.user_id).order(order_column, desc=True).execute().data

    def select_grocery_items(self, txn_id):
        return self.client.table("grocery_items").select("item_name,quantity,unit,item_amount").eq("txn_id", txn_id).eq("user_id", self.user_id).order("id").execute().data


conn = CloudConnection(supabase, CURRENT_USER_ID)


# ==================================================
# 4. HELPER FUNCTIONS
# ==================================================

CURRENCIES = {
    "EUR": {"name": "Euro", "symbol": "€"},
    "USD": {"name": "US Dollar", "symbol": "$"},
    "INR": {"name": "Indian Rupee", "symbol": "₹"},
    "GBP": {"name": "British Pound", "symbol": "£"},
    "CHF": {"name": "Swiss Franc", "symbol": "Fr."},
    "CAD": {"name": "Canadian Dollar", "symbol": "C$"},
    "AUD": {"name": "Australian Dollar", "symbol": "A$"},
    "JPY": {"name": "Japanese Yen", "symbol": "¥"},
}

CURRENCY_CODE = st.session_state.get("bloom_currency", "EUR")
CURRENCY_SYMBOL = CURRENCIES[CURRENCY_CODE]["symbol"]


def money(value):
    return f"{CURRENCY_SYMBOL}{float(value or 0):,.2f}"


# Keep the existing helper name so all existing screens use the preference.
euro = money


def load_transactions():
    rows = conn.select_all("transactions", "txn_date")
    frame = pd.DataFrame(rows)
    if frame.empty:
        return pd.DataFrame(columns=["id", "txn_date", "txn_type", "category", "description", "merchant", "amount", "payment_method", "grocery_mode", "gross_amount", "deductions", "income_source", "income_status", "expected_date", "is_recurring"])
    return frame.sort_values(["txn_date", "id"], ascending=[False, False]).reset_index(drop=True)


def load_commitments():
    rows = conn.select_all("commitments", "id")
    return pd.DataFrame(rows)


# ==================================================
# 5. HEADER AND NAVIGATION
# ==================================================

st.title("🌷 Bloom")

st.caption(
    "A softer, clearer way to understand your money. "
    "Your 2027, one decision at a time."
)

with st.sidebar:

    st.markdown("## Your money space")
    st.caption("Signed in: " + st.session_state.get("bloom_user_id", "")[:8] + "…")
    if st.button("Log out", use_container_width=True):
        try:
            supabase.auth.sign_out()
        finally:
            for key in ["bloom_access_token", "bloom_refresh_token", "bloom_user_id", "bloom_supabase_client"]:
                st.session_state.pop(key, None)
        st.rerun()

    page = st.radio(
        "Navigate",
        [
            "Overview",
            "Income Management",
            "Add transaction",
            "Groceries",
            "My commitments",
            "Budgets",
            "Transactions",
            "Reports",
        ],
        label_visibility="collapsed",
    )

    st.divider()

    st.markdown("**Display currency**")
    currency_options = list(CURRENCIES.keys())
    selected_currency = st.selectbox(
        "Choose currency",
        currency_options,
        index=currency_options.index(CURRENCY_CODE),
        format_func=lambda code: f"{code} · {CURRENCIES[code]['symbol']} — {CURRENCIES[code]['name']}",
        key="bloom_currency_picker",
        label_visibility="collapsed",
    )
    if st.button("Save currency", use_container_width=True):
        try:
            supabase.auth.update_user({"data": {"bloom_currency": selected_currency}})
            st.session_state["bloom_currency"] = selected_currency
            st.success("Currency display preference saved.")
            st.rerun()
        except Exception:
            st.error("Could not save your currency preference. Please try again.")

    st.caption("This changes symbols only. Stored amounts are not converted.")
    st.caption("Your records are stored privately in your Bloom account.")


df = load_transactions()

# Keep the dashboard on the month of the latest saved record.
# A new widget key also avoids Streamlit retaining the old hard-coded
# January 2027 selection from an earlier version of Bloom.
DASHBOARD_MONTH_KEY = "bloom_dashboard_month_v2"
if "bloom_jump_to_month" in st.session_state:
    try:
        st.session_state[DASHBOARD_MONTH_KEY] = date.fromisoformat(
            st.session_state["bloom_jump_to_month"]
        )
    except (TypeError, ValueError):
        st.session_state[DASHBOARD_MONTH_KEY] = date.today().replace(day=1)
    del st.session_state["bloom_jump_to_month"]
elif DASHBOARD_MONTH_KEY not in st.session_state:
    st.session_state[DASHBOARD_MONTH_KEY] = date.today().replace(day=1)

selected_month = st.sidebar.date_input(
    "Choose a month",
    key=DASHBOARD_MONTH_KEY
)

month_key = selected_month.strftime("%Y-%m")

month_df = (
    df[df["txn_date"].str.startswith(month_key)]
    if not df.empty
    else df.copy()
)


# ==================================================
# 6. OVERVIEW
# ==================================================

if page == "Overview":

    st.subheader("Your monthly overview")

    st.markdown(
        f"<p class='small-muted'>"
        f"A snapshot of {selected_month.strftime('%B %Y')}"
        f"</p>",
        unsafe_allow_html=True
    )

    income = (
        month_df.loc[
            (month_df.txn_type == "Income")
            & (month_df.income_status.fillna("Received") == "Received"),
            "amount"
        ].sum()
        if not month_df.empty else 0
    )

    expected_income = (
        month_df.loc[
            (month_df.txn_type == "Income")
            & (month_df.income_status == "Pending"),
            "amount"
        ].sum()
        if not month_df.empty else 0
    )

    expenses = (
        month_df.loc[
            month_df.txn_type == "Expense",
            "amount"
        ].sum()
        if not month_df.empty else 0
    )

    savings = (
        month_df.loc[
            (month_df.txn_type == "Expense")
            & (month_df.category == "Savings"),
            "amount"
        ].sum()
        if not month_df.empty else 0
    )

    remaining = income - expenses

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Income", euro(income))
    c2.metric("Expenses", euro(expenses))
    c3.metric("Remaining", euro(remaining))
    c4.metric("Moved to savings", euro(savings))

    commitments = load_commitments()

    pending = (
        commitments[commitments.status == "Pending"]
        if not commitments.empty
        else commitments
    )

    still_needed = (
        (pending.amount - pending.saved_amount)
        .clip(lower=0).sum()
        if not pending.empty else 0
    )

    reserved = (
        pending.saved_amount.sum()
        if not pending.empty else 0
    )
    available = remaining - reserved

    st.info(
        f"Money still needed for your pending commitments: "
        f"**{euro(still_needed)}**"
    )

    extra1, extra2, extra3 = st.columns(3)
    extra1.metric("Expected income (not received)", euro(expected_income))
    extra2.metric("Money reserved for commitments", euro(reserved))
    extra3.metric("Available after reservations", euro(available))

    # Full-year 2027 summary. It is calculated from the same transaction table,
    # so every saved, edited, or deleted record updates the figures on rerun.
    year_df = df[df.txn_date.str.startswith("2027")] if not df.empty else df.copy()
    year_income = (
        year_df.loc[(year_df.txn_type == "Income") & (year_df.income_status.fillna("Received") == "Received"), "amount"].sum()
        if not year_df.empty else 0
    )
    year_expenses = (
        year_df.loc[year_df.txn_type == "Expense", "amount"].sum()
        if not year_df.empty else 0
    )
    st.markdown("### 2027 financial summary")
    y1, y2, y3 = st.columns(3)
    y1.metric("2027 income received", euro(year_income))
    y2.metric("2027 expenses", euro(year_expenses))
    y3.metric("2027 remaining", euro(year_income - year_expenses))

    left, right = st.columns([1.25, 1])

    with left:

        st.markdown("### Where your money went")

        expenses_df = (
            month_df[month_df.txn_type == "Expense"]
            if not month_df.empty else month_df
        )

        if not expenses_df.empty:

            grouped = (
                expenses_df.groupby(
                    "category",
                    as_index=False
                )["amount"]
                .sum()
                .sort_values(
                    "amount",
                    ascending=False
                )
            )

            fig = px.pie(
                grouped,
                names="category",
                values="amount",
                hole=.62,
                color_discrete_sequence=[
                    "#76517E", "#A78BB0", "#D8C6DE",
                    "#B88C9D", "#E6B8A2", "#8F9B8A",
                    "#C6A7C9", "#9B7A9F", "#D9BFAE",
                    "#A8B5A0", "#C7B4D4", "#E2D5E8",
                ]
            )

            fig.update_layout(
                margin=dict(t=10, b=10, l=10, r=10),
                legend_title="",
                paper_bgcolor="rgba(0,0,0,0)",
                font_color="#302536",
                xaxis=dict(color="#49334F", gridcolor="#EEE6EF", zerolinecolor="#DCCDDD"),
                yaxis=dict(color="#49334F", gridcolor="#EEE6EF", zerolinecolor="#DCCDDD"),
                legend=dict(font=dict(color="#302536"))
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.info(
                "No expenses yet for this month."
            )

    with right:

        st.markdown("### Recent activity")

        if not month_df.empty:

            recent = month_df.head(7)[
                [
                    "txn_date",
                    "description",
                    "category",
                    "amount",
                    "txn_type"
                ]
            ].copy()

            recent["amount"] = recent.apply(
                lambda r:
                ("+" if r.txn_type == "Income" else "−")
                + euro(r.amount),
                axis=1
            )

            st.dataframe(
                recent.drop(columns="txn_type"),
                hide_index=True,
                use_container_width=True
            )

        else:

            st.write(
                "Your recent transactions will appear here."
            )

        st.markdown("### A gentle reminder")

        st.info(
            "Small, consistent tracking is more useful "
            "than trying to be perfect."
        )


# ==================================================
# 7. INCOME MANAGEMENT
# ==================================================

elif page == "Income Management":

    st.subheader("💶 Income management")
    st.write(
        "Track salary and other income with gross pay, deductions, "
        "net pay, expected dates and payment status."
    )
    st.caption(
        "Only income marked Received is included in your actual balance. "
        "Pending income is shown as expected money, not money you have received."
    )

    with st.form("income_add_form", clear_on_submit=True):
        st.markdown("### Add income")
        left, right = st.columns(2)
        with left:
            source = st.text_input("Income source / employer", placeholder="e.g. Part-time job")
            income_kind = st.selectbox("Income type", ["Salary", "Working student job", "Internship", "Freelance", "Scholarship", "Other"])
            gross = st.number_input(f"Gross amount ({CURRENCY_SYMBOL})", min_value=0.01, value=1000.00, step=50.00)
            deductions = st.number_input(f"Tax and other deductions ({CURRENCY_SYMBOL})", min_value=0.00, value=0.00, step=10.00)
        with right:
            status = st.selectbox("Payment status", ["Received", "Pending"])
            date_label = "Date received" if status == "Received" else "Expected payment date"
            payment_date = st.date_input(date_label, value=date.today())
            recurring = st.checkbox("This is recurring income (e.g. monthly salary)")
            pay_method = st.selectbox("Payment method", PAYMENT_METHODS, key="income_payment_method")
            notes = st.text_input("Notes (optional)", placeholder="e.g. December salary")

        net = max(float(gross) - float(deductions), 0.0)
        st.info(f"Calculated net amount: **{euro(net)}**")
        add_income = st.form_submit_button("Save income", use_container_width=True)

        if add_income:
            if not source.strip():
                st.error("Please enter the income source or employer.")
            elif deductions > gross:
                st.error("Deductions cannot be higher than gross income.")
            else:
                date_text = payment_date.isoformat()
                conn.execute(
                    """INSERT INTO transactions (
                        txn_date, txn_type, category, description, merchant,
                        amount, payment_method, grocery_mode, gross_amount,
                        deductions, income_source, income_status, expected_date,
                        is_recurring
                    ) VALUES (?, 'Income', ?, ?, ?, ?, ?, '', ?, ?, ?, ?, ?, ?)""",
                    (
                        date_text, income_kind, notes.strip() or income_kind,
                        source.strip(), float(net), pay_method, float(gross),
                        float(deductions), source.strip(), status,
                        date_text if status == "Pending" else None,
                        1 if recurring else 0
                    )
                )
                conn.commit()
                st.session_state["bloom_jump_to_month"] = date_text
                st.success("Income saved. Your dashboard has been updated.")
                st.rerun()

    income_df = load_transactions()
    income_df = income_df[income_df.txn_type == "Income"].copy()

    st.markdown("### Income history")
    if income_df.empty:
        st.info("No income records yet. Add your salary or another income source above.")
    else:
        view = income_df.copy()
        view["Status"] = view.income_status.fillna("Received")
        view["Source"] = view.income_source.fillna("").replace("", "Existing income")
        view[f"Gross ({CURRENCY_SYMBOL})"] = view.gross_amount.fillna(view.amount)
        view[f"Deductions ({CURRENCY_SYMBOL})"] = view.deductions.fillna(0)
        view[f"Net ({CURRENCY_SYMBOL})"] = view.amount
        view["Recurring"] = view.is_recurring.fillna(0).map({0: "No", 1: "Yes"})
        st.dataframe(
            view[["id", "txn_date", "Source", "category", f"Gross ({CURRENCY_SYMBOL})", f"Deductions ({CURRENCY_SYMBOL})", f"Net ({CURRENCY_SYMBOL})", "Status", "Recurring"]].rename(columns={"id": "ID", "txn_date": "Payment / expected date", "category": "Income type"}),
            hide_index=True,
            use_container_width=True
        )

        received_total = view.loc[view.Status == "Received", f"Net ({CURRENCY_SYMBOL})"].sum()
        pending_total = view.loc[view.Status == "Pending", f"Net ({CURRENCY_SYMBOL})"].sum()
        a, b = st.columns(2)
        a.metric("Total income received", euro(received_total))
        b.metric("Expected / pending income", euro(pending_total))

        st.markdown("### Update or delete an income record")
        income_ids = income_df.id.tolist()
        selected_income_id = st.selectbox(
            "Choose income record",
            income_ids,
            format_func=lambda x: f"#{x} · {income_df.loc[income_df.id == x, 'income_source'].iloc[0] or 'Income'} · {euro(income_df.loc[income_df.id == x, 'amount'].iloc[0])}"
        )
        income_row = income_df[income_df.id == selected_income_id].iloc[0]
        current_status = income_row.income_status if income_row.income_status in ["Received", "Pending"] else "Received"
        current_date = date.fromisoformat(income_row.txn_date)
        current_gross = float(income_row.gross_amount or income_row.amount)
        current_deductions = float(income_row.deductions or 0)

        with st.form("income_edit_form"):
            e1, e2 = st.columns(2)
            with e1:
                edit_source = st.text_input("Source / employer", value=income_row.income_source or income_row.merchant or "")
                edit_type = st.selectbox("Income type", ["Salary", "Working student job", "Internship", "Freelance", "Scholarship", "Other"], index=( ["Salary", "Working student job", "Internship", "Freelance", "Scholarship", "Other"].index(income_row.category) if income_row.category in ["Salary", "Working student job", "Internship", "Freelance", "Scholarship", "Other"] else 0))
                edit_gross = st.number_input(f"Gross amount ({CURRENCY_SYMBOL})", min_value=0.01, value=current_gross, step=50.0)
                edit_deductions = st.number_input(f"Deductions ({CURRENCY_SYMBOL})", min_value=0.0, value=current_deductions, step=10.0)
            with e2:
                edit_status = st.selectbox("Payment status", ["Received", "Pending"], index=0 if current_status == "Received" else 1)
                edit_date = st.date_input("Date received / expected", value=current_date)
                edit_recurring = st.checkbox("Recurring income", value=bool(income_row.is_recurring or 0))
                edit_method = st.selectbox("Payment method", PAYMENT_METHODS, index=PAYMENT_METHODS.index(income_row.payment_method if income_row.payment_method in PAYMENT_METHODS else "Other"), key="edit_income_method")
                edit_notes = st.text_input("Notes", value=income_row.description or "")
            save_income_changes = st.form_submit_button("Save income changes")
            if save_income_changes:
                if not edit_source.strip():
                    st.error("Please enter the income source.")
                elif edit_deductions > edit_gross:
                    st.error("Deductions cannot be higher than gross income.")
                else:
                    edit_date_text = edit_date.isoformat()
                    conn.execute(
                        """UPDATE transactions SET txn_date=?, category=?, description=?,
                        merchant=?, amount=?, payment_method=?, gross_amount=?, deductions=?,
                        income_source=?, income_status=?, expected_date=?, is_recurring=?
                        WHERE id=? AND txn_type='Income'""",
                        (edit_date_text, edit_type, edit_notes.strip(), edit_source.strip(),
                         float(edit_gross-edit_deductions), edit_method, float(edit_gross),
                         float(edit_deductions), edit_source.strip(), edit_status,
                         edit_date_text if edit_status == "Pending" else None,
                         1 if edit_recurring else 0, int(selected_income_id))
                    )
                    conn.commit()
                    st.session_state["bloom_jump_to_month"] = edit_date_text
                    st.success("Income record updated.")
                    st.rerun()

        if st.button("Delete selected income record"):
            conn.execute("DELETE FROM transactions WHERE id=? AND txn_type='Income'", (int(selected_income_id),))
            conn.commit()
            st.success("Income record deleted.")
            st.rerun()


# ==================================================
# 8. ADD TRANSACTION
# ==================================================

elif page == "Add transaction":

    st.subheader("Add a transaction")

    st.write(
        "Record money coming in or going out."
    )

    with st.form(
        "transaction_form",
        clear_on_submit=True
    ):

        col1, col2 = st.columns(2)

        with col1:

            txn_date = st.date_input(
                "Date",
                value=date.today()
            )

            txn_type = st.selectbox(
                "Type",
                EXPENSE_TYPES
            )

            category = st.selectbox(
                "Category",
                CATEGORIES
            )

            amount = st.number_input(
                f"Amount ({CURRENCY_SYMBOL})",
                min_value=0.01,
                value=1.00,
                step=1.00
            )

        with col2:

            merchant = st.text_input(
                "Shop / merchant",
                placeholder="e.g. Lidl, REWE"
            )

            description = st.text_input(
                "Description",
                placeholder="e.g. Weekly groceries"
            )

            payment_method = st.selectbox(
                "Payment method",
                PAYMENT_METHODS
            )

            grocery_mode = st.selectbox(
                "Grocery entry type",
                [
                    "Not a grocery purchase",
                    "Whole supermarket receipt",
                    "Individual grocery purchase"
                ]
            )

        submitted = st.form_submit_button(
            "Save transaction",
            use_container_width=True
        )

        if submitted:

            mode = (
                grocery_mode
                if category == "Groceries"
                and txn_type == "Expense"
                else ""
            )

            conn.execute(
                """
                INSERT INTO transactions (
                    txn_date,
                    txn_type,
                    category,
                    description,
                    merchant,
                    amount,
                    payment_method,
                    grocery_mode
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    txn_date.isoformat(),
                    txn_type,
                    category,
                    description.strip(),
                    merchant.strip(),
                    float(amount),
                    payment_method,
                    mode
                )
            )

            conn.commit()
            st.session_state["bloom_jump_to_month"] = txn_date.isoformat()

            st.success("Transaction saved! 🌷")
            st.rerun()


# ==================================================
# 9. GROCERY TRACKER
# ==================================================

elif page == "Groceries":

    st.subheader("🛒 Grocery tracker")

    st.write(
        "Record a complete supermarket receipt "
        "or enter individual grocery items."
    )

    tab_receipt, tab_items = st.tabs(
        ["Whole receipt", "Individual items"]
    )

    # WHOLE RECEIPT

    with tab_receipt:

        with st.form(
            "receipt_form",
            clear_on_submit=True
        ):

            d = st.date_input(
                "Purchase date",
                value=date.today(),
                key="receipt_date"
            )

            shop = st.text_input(
                "Supermarket",
                placeholder="Lidl, Aldi, REWE…"
            )

            total = st.number_input(
                f"Receipt total ({CURRENCY_SYMBOL})",
                min_value=0.01,
                value=1.00,
                step=1.00
            )

            pay = st.selectbox(
                "Payment method",
                PAYMENT_METHODS,
                key="receipt_pay"
            )

            note = st.text_input(
                "Notes",
                placeholder="Weekly groceries"
            )

            ok = st.form_submit_button(
                "Save receipt",
                use_container_width=True
            )

            if ok:

                conn.execute(
                    """
                    INSERT INTO transactions (
                        txn_date,
                        txn_type,
                        category,
                        description,
                        merchant,
                        amount,
                        payment_method,
                        grocery_mode
                    )
                    VALUES (
                        ?, 'Expense', 'Groceries',
                        ?, ?, ?, ?,
                        'Whole supermarket receipt'
                    )
                    """,
                    (
                        d.isoformat(),
                        note.strip() or "Supermarket receipt",
                        shop.strip(),
                        float(total),
                        pay
                    )
                )

                conn.commit()

                st.success("Receipt saved.")
                st.rerun()

    # INDIVIDUAL ITEMS

    with tab_items:

        with st.form(
            "items_form",
            clear_on_submit=True
        ):

            d = st.date_input(
                "Purchase date",
                value=date.today(),
                key="items_date"
            )

            shop = st.text_input(
                "Supermarket",
                placeholder="Lidl, Aldi, REWE…",
                key="items_shop"
            )

            pay = st.selectbox(
                "Payment method",
                PAYMENT_METHODS,
                key="items_pay"
            )

            st.markdown("**Enter up to five items**")

            item_rows = []

            for i in range(5):

                a, b, c, e = st.columns(
                    [2, 1, 1, 1]
                )

                name = a.text_input(
                    "Item",
                    key=f"item_name_{i}",
                    placeholder="e.g. Milk"
                )

                qty = b.number_input(
                    "Quantity",
                    min_value=0.0,
                    value=0.0,
                    step=1.0,
                    key=f"item_qty_{i}"
                )

                unit = c.text_input(
                    "Unit",
                    key=f"item_unit_{i}",
                    value="item"
                )

                price = e.number_input(
                    f"Price ({CURRENCY_SYMBOL})",
                    min_value=0.0,
                    value=0.0,
                    step=0.5,
                    key=f"item_price_{i}"
                )

                item_rows.append(
                    (
                        name.strip(),
                        float(qty),
                        unit.strip(),
                        float(price)
                    )
                )

            ok = st.form_submit_button(
                "Save grocery items",
                use_container_width=True
            )

            if ok:

                valid = [
                    r for r in item_rows
                    if r[0] and r[1] > 0
                ]

                if not valid:

                    st.error(
                        "Enter at least one item "
                        "with a name and quantity."
                    )

                else:

                    total = sum(
                        r[3] for r in valid
                    )

                    cur = conn.execute(
                        """
                        INSERT INTO transactions (
                            txn_date,
                            txn_type,
                            category,
                            description,
                            merchant,
                            amount,
                            payment_method,
                            grocery_mode
                        )
                        VALUES (
                            ?, 'Expense', 'Groceries',
                            'Individual grocery items',
                            ?, ?, ?,
                            'Individual grocery purchase'
                        )
                        """,
                        (
                            d.isoformat(),
                            shop.strip(),
                            total,
                            pay
                        )
                    )

                    txn_id = cur.lastrowid

                    conn.executemany(
                        """
                        INSERT INTO grocery_items (
                            txn_id,
                            item_name,
                            quantity,
                            unit,
                            item_amount
                        )
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        [
                            (txn_id, *r)
                            for r in valid
                        ]
                    )

                    conn.commit()

                    st.success(
                        f"Saved {len(valid)} items "
                        f"totalling {euro(total)}."
                    )

                    st.rerun()

    # GROCERY HISTORY

    st.markdown("### Recent grocery records")

    groceries = (
        df[
            (df.category == "Groceries")
            & (df.txn_type == "Expense")
        ]
        if not df.empty else df
    )

    if not groceries.empty:

        st.dataframe(
            groceries[
                [
                    "txn_date",
                    "merchant",
                    "description",
                    "amount",
                    "payment_method",
                    "grocery_mode"
                ]
            ],
            hide_index=True,
            use_container_width=True
        )

        item_txns = groceries[
            groceries.grocery_mode
            == "Individual grocery purchase"
        ]

        if not item_txns.empty:

            st.markdown("**Saved individual items**")

            ids = item_txns.id.tolist()

            chosen = st.selectbox(
                "Choose a grocery entry",
                ids,
                format_func=lambda x:
                f"#{x} · "
                f"{item_txns.loc[item_txns.id == x, 'txn_date'].iloc[0]}"
                f" · "
                f"{euro(item_txns.loc[item_txns.id == x, 'amount'].iloc[0])}"
            )

            items = pd.DataFrame(conn.select_grocery_items(int(chosen)))

            st.dataframe(
                items,
                hide_index=True,
                use_container_width=True
            )

    else:

        st.info(
            "Your grocery purchases will appear here."
        )


# ==================================================
# 10. MY COMMITMENTS
# ==================================================

elif page == "My commitments":

    st.subheader("💌 My commitments")

    st.write(
        "Keep track of money you need to give someone "
        "or save for a specific purpose."
    )

    with st.form(
        "commitment_form",
        clear_on_submit=True
    ):

        c1, c2 = st.columns(2)

        with c1:

            person = st.text_input(
                "Person / recipient",
                placeholder="e.g. Lopa"
            )

            amount = st.number_input(
                f"Total amount ({CURRENCY_SYMBOL})",
                min_value=0.01,
                value=200.00,
                step=10.00
            )

            purpose = st.text_input(
                "Why are you keeping this money?",
                placeholder="e.g. Return borrowed money"
            )

        with c2:

            has_due_date = st.checkbox("Add a deadline?")
            due = st.date_input(
                "Deadline",
                value=date.today(),
                disabled=not has_due_date
            )

            saved = st.number_input(
                f"Amount already set aside ({CURRENCY_SYMBOL})",
                min_value=0.0,
                value=0.0,
                step=10.0
            )

            notes = st.text_input(
                "Extra notes (optional)"
            )

        submit = st.form_submit_button(
            "Add commitment",
            use_container_width=True
        )

        if submit:

            if not person.strip() or not purpose.strip():

                st.error(
                    "Please enter both a person and a purpose."
                )

            elif saved > amount:

                st.error(
                    "The amount set aside cannot be greater "
                    "than the total amount."
                )

            else:

                conn.execute(
                    """
                    INSERT INTO commitments (
                        person,
                        purpose,
                        amount,
                        saved_amount,
                        due_date,
                        status,
                        notes,
                        created_at
                    )
                    VALUES (?, ?, ?, ?, ?, 'Pending', ?, ?)
                    """,
                    (
                        person.strip(),
                        purpose.strip(),
                        float(amount),
                        float(saved),
                        due.isoformat() if has_due_date else None,
                        notes.strip(),
                        date.today().isoformat()
                    )
                )

                conn.commit()

                st.success("Commitment added.")
                st.rerun()

    # COMMITMENT SUMMARY

    commitments = load_commitments()

    if not commitments.empty:

        pending = commitments[
            commitments.status == "Pending"
        ]

        total_committed = pending.amount.sum()
        total_saved = pending.saved_amount.sum()

        total_remaining = (
            pending.amount - pending.saved_amount
        ).clip(lower=0).sum()

        a, b, c = st.columns(3)

        a.metric(
            "Pending commitments",
            euro(total_committed)
        )

        b.metric(
            "Set aside",
            euro(total_saved)
        )

        c.metric(
            "Still need to save",
            euro(total_remaining)
        )

        st.markdown("### Your list")

        display = commitments.copy()

        display[f"Still needed ({CURRENCY_SYMBOL})"] = (
            display.amount - display.saved_amount
        ).clip(lower=0)

        st.dataframe(
            display[
                [
                    "id",
                    "person",
                    "purpose",
                    "amount",
                    "saved_amount",
                    f"Still needed ({CURRENCY_SYMBOL})",
                    "due_date",
                    "status"
                ]
            ].rename(
                columns={
                    "person": "Person",
                    "purpose": "Purpose",
                    "amount": f"Total ({CURRENCY_SYMBOL})",
                    "saved_amount": f"Set aside ({CURRENCY_SYMBOL})",
                    "due_date": "Deadline"
                }
            ),
            hide_index=True,
            use_container_width=True
        )

        # UPDATE COMMITMENT

        st.markdown("### Update a commitment")

        options = commitments.id.tolist()

        selected_id = st.selectbox(
            "Choose commitment",
            options,
            format_func=lambda x:
            f"#{x} · "
            f"{commitments.loc[commitments.id == x, 'person'].iloc[0]}"
            f" — "
            f"{commitments.loc[commitments.id == x, 'purpose'].iloc[0]}"
        )

        row = commitments[
            commitments.id == selected_id
        ].iloc[0]

        with st.form("update_commitment"):

            new_saved = st.number_input(
                f"Amount set aside ({CURRENCY_SYMBOL})",
                min_value=0.0,
                max_value=float(row.amount),
                value=min(
                    float(row.saved_amount),
                    float(row.amount)
                ),
                step=5.0
            )

            new_status = st.selectbox(
                "Status",
                ["Pending", "Paid / Completed"],
                index=(
                    0 if row.status == "Pending" else 1
                )
            )

            update = st.form_submit_button(
                "Update commitment"
            )

            if update:

                conn.execute(
                    """
                    UPDATE commitments
                    SET saved_amount = ?,
                        status = ?
                    WHERE id = ?
                    """,
                    (
                        float(new_saved),
                        new_status,
                        int(selected_id)
                    )
                )

                conn.commit()

                st.success("Commitment updated.")
                st.rerun()

        # DELETE COMMITMENT

        if st.button("Delete selected commitment"):

            conn.execute(
                "DELETE FROM commitments WHERE id = ?",
                (int(selected_id),)
            )

            conn.commit()

            st.success("Commitment deleted.")
            st.rerun()

    else:

        st.info(
            "No commitments yet. Add the first person "
            "or purpose above."
        )


# ==================================================
# 11. MONTHLY BUDGETS
# ==================================================

elif page == "Budgets":

    st.subheader("Monthly budgets")

    st.write(
        "Set a spending limit for each category."
    )

    budget_rows = conn.execute(
        """
        SELECT category, amount
        FROM budgets
        WHERE month = ?
        ORDER BY category
        """,
        (month_key,)
    ).fetchall()

    existing = {
        r[0]: r[1]
        for r in budget_rows
    }

    chosen_cat = st.selectbox(
        "Category to budget",
        CATEGORIES
    )

    current_budget = float(
        existing.get(chosen_cat, 0.0)
    )

    with st.form("budget_form"):

        budget_amount = st.number_input(
            f"Monthly limit ({CURRENCY_SYMBOL})",
            min_value=0.0,
            value=current_budget,
            step=10.0
        )

        save_budget = st.form_submit_button(
            "Save budget"
        )

        if save_budget:

            existing_budget = supabase.table("budgets").select("id").eq("user_id", CURRENT_USER_ID).eq("month", month_key).eq("category", chosen_cat).limit(1).execute().data
            if existing_budget:
                supabase.table("budgets").update({"amount": float(budget_amount)}).eq("id", existing_budget[0]["id"]).eq("user_id", CURRENT_USER_ID).execute()
            else:
                supabase.table("budgets").insert({"user_id": CURRENT_USER_ID, "month": month_key, "category": chosen_cat, "amount": float(budget_amount)}).execute()

            conn.commit()

            st.success("Budget saved.")
            st.rerun()

    st.markdown("### Your budget progress")

    spent = (
        month_df[
            month_df.txn_type == "Expense"
        ].groupby("category")["amount"].sum().to_dict()
        if not month_df.empty else {}
    )

    all_cats = sorted(
        set(existing) | set(spent)
    )

    if all_cats:

        for cat in all_cats:

            limit = float(existing.get(cat, 0))
            actual = float(spent.get(cat, 0))

            st.write(
                f"**{cat}** · {euro(actual)} spent"
                + (
                    f" of {euro(limit)}"
                    if limit else " · no limit set"
                )
            )

            if limit > 0:

                st.progress(
                    min(actual / limit, 1.0)
                )

                if actual > limit:

                    st.caption(
                        f"You are {euro(actual-limit)} "
                        "over this budget."
                    )

    else:

        st.info(
            "Set your first monthly category budget above."
        )


# ==================================================
# 12. TRANSACTIONS: EDIT AND DELETE
# ==================================================

elif page == "Transactions":

    st.subheader("All transactions")

    if not df.empty:

        search = st.text_input(
            "Search description, shop or category"
        )

        filtered = df.copy()

        if search:

            mask = (
                filtered[
                    ["description", "merchant", "category"]
                ]
                .fillna("")
                .astype(str)
                .apply(
                    lambda col:
                    col.str.contains(
                        search,
                        case=False,
                        regex=False
                    )
                )
                .any(axis=1)
            )

            filtered = filtered[mask]

        st.dataframe(
            filtered[
                [
                    "id",
                    "txn_date",
                    "txn_type",
                    "category",
                    "description",
                    "merchant",
                    "amount",
                    "payment_method",
                    "grocery_mode"
                ]
            ],
            hide_index=True,
            use_container_width=True
        )

        st.download_button(
            "Download transactions as CSV",
            data=filtered.to_csv(
                index=False
            ).encode("utf-8"),
            file_name="money_tracker_transactions.csv",
            mime="text/csv"
        )

        st.markdown("### Edit or delete a transaction")

        ids = filtered.id.tolist()

        if ids:

            selected_id = st.selectbox(
                "Choose transaction ID",
                ids
            )

            row = df[
                df.id == selected_id
            ].iloc[0]

            with st.form("edit_transaction"):

                a, b = st.columns(2)

                with a:

                    new_date = st.date_input(
                        "Date",
                        value=date.fromisoformat(
                            row.txn_date
                        )
                    )

                    new_type = st.selectbox(
                        "Type",
                        EXPENSE_TYPES,
                        index=EXPENSE_TYPES.index(
                            row.txn_type
                        )
                    )

                    new_category = st.selectbox(
                        "Category",
                        CATEGORIES,
                        index=(
                            CATEGORIES.index(row.category)
                            if row.category in CATEGORIES
                            else 0
                        )
                    )

                    new_amount = st.number_input(
                        f"Amount ({CURRENCY_SYMBOL})",
                        min_value=0.01,
                        value=float(row.amount),
                        step=1.0
                    )

                with b:

                    new_description = st.text_input(
                        "Description",
                        value=row.description or ""
                    )

                    new_merchant = st.text_input(
                        "Shop / merchant",
                        value=row.merchant or ""
                    )

                    old_method = (
                        row.payment_method
                        if row.payment_method in PAYMENT_METHODS
                        else "Other"
                    )

                    new_payment = st.selectbox(
                        "Payment method",
                        PAYMENT_METHODS,
                        index=PAYMENT_METHODS.index(
                            old_method
                        )
                    )

                save = st.form_submit_button(
                    "Save changes"
                )

                if save:

                    conn.execute(
                        """
                        UPDATE transactions
                        SET txn_date = ?,
                            txn_type = ?,
                            category = ?,
                            description = ?,
                            merchant = ?,
                            amount = ?,
                            payment_method = ?
                        WHERE id = ?
                        """,
                        (
                            new_date.isoformat(),
                            new_type,
                            new_category,
                            new_description.strip(),
                            new_merchant.strip(),
                            float(new_amount),
                            new_payment,
                            int(selected_id)
                        )
                    )

                    conn.commit()

                    st.success("Transaction updated.")
                    st.rerun()

            if st.button(
                "Delete selected transaction"
            ):

                conn.execute(
                    "DELETE FROM grocery_items WHERE txn_id = ?",
                    (int(selected_id),)
                )

                conn.execute(
                    "DELETE FROM transactions WHERE id = ?",
                    (int(selected_id),)
                )

                conn.commit()

                st.success("Transaction deleted.")
                st.rerun()

    else:

        st.info(
            "No transactions yet. Start by adding one."
        )


# ==================================================
# 13. REPORTS
# ==================================================

elif page == "Reports":

    st.subheader("Your spending reports")

    if not df.empty:

        expenses_all = df[
            df.txn_type == "Expense"
        ].copy()

        if not expenses_all.empty:

            expenses_all["month"] = (
                expenses_all.txn_date.str[:7]
            )

            monthly = (
                expenses_all.groupby(
                    "month",
                    as_index=False
                ).amount.sum()
            )

            fig = px.bar(
                monthly,
                x="month",
                y="amount",
                title="Expenses by month",
                text_auto=".2f",
                color_discrete_sequence=["#B99BC4"]
            )

            fig.update_traces(
                marker_line_color="#76517E",
                marker_line_width=1,
                textfont=dict(color="#302536", size=12),
                textposition="outside",
                cliponaxis=False,
                hovertemplate=f"Month: %{{x}}<br>Expenses: {CURRENCY_SYMBOL}%{{y:,.2f}}<extra></extra>"
            )
            fig.update_layout(
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                font=dict(family="DM Sans, sans-serif", color="#302536", size=13),
                title=dict(font=dict(color="#49334F", size=18)),
                yaxis_title=f"Amount ({CURRENCY_SYMBOL})",
                xaxis_title="",
                xaxis=dict(color="#49334F", tickfont=dict(color="#49334F", size=12), gridcolor="#F1EAF4", zerolinecolor="#DCCDDD", linecolor="#DCCDDD"),
                yaxis=dict(color="#49334F", tickfont=dict(color="#49334F", size=12), title_font=dict(color="#49334F"), gridcolor="#F1EAF4", zerolinecolor="#DCCDDD", linecolor="#DCCDDD", rangemode="tozero"),
                hoverlabel=dict(bgcolor="#FFF9F5", bordercolor="#B99BC4", font=dict(color="#302536", size=12)),
                margin=dict(t=65, b=55, l=65, r=25)
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.markdown(
                "### Grocery spending by shop"
            )

            groceries = expenses_all[
                expenses_all.category == "Groceries"
            ]

            if not groceries.empty:

                shops = (
                    groceries.groupby(
                        "merchant",
                        as_index=False
                    ).amount.sum()
                    .sort_values(
                        "amount",
                        ascending=False
                    )
                )

                shops["merchant"] = (
                    shops.merchant
                    .replace("", "Not specified")
                    .fillna("Not specified")
                )

                fig2 = px.bar(
                    shops,
                    x="merchant",
                    y="amount",
                    title="Groceries by supermarket",
                    text_auto=".2f",
                    color_discrete_sequence=["#C7B0D0"]
                )

                fig2.update_traces(
                    marker_line_color="#76517E",
                    marker_line_width=1,
                    textfont=dict(color="#302536", size=12),
                    textposition="outside",
                    cliponaxis=False,
                    hovertemplate=f"Shop: %{{x}}<br>Spending: {CURRENCY_SYMBOL}%{{y:,.2f}}<extra></extra>"
                )
                fig2.update_layout(
                    paper_bgcolor="#FFFFFF",
                    plot_bgcolor="#FFFFFF",
                    font=dict(family="DM Sans, sans-serif", color="#302536", size=13),
                    title=dict(font=dict(color="#49334F", size=18)),
                    yaxis_title=f"Amount ({CURRENCY_SYMBOL})",
                    xaxis_title="",
                    xaxis=dict(color="#49334F", tickfont=dict(color="#49334F", size=12), gridcolor="#F1EAF4", zerolinecolor="#DCCDDD", linecolor="#DCCDDD"),
                    yaxis=dict(color="#49334F", tickfont=dict(color="#49334F", size=12), title_font=dict(color="#49334F"), gridcolor="#F1EAF4", zerolinecolor="#DCCDDD", linecolor="#DCCDDD", rangemode="tozero"),
                    hoverlabel=dict(bgcolor="#FFF9F5", bordercolor="#B99BC4", font=dict(color="#302536", size=12)),
                    margin=dict(t=65, b=70, l=65, r=25)
                )

                st.plotly_chart(
                    fig2,
                    use_container_width=True
                )

        else:

            st.info(
                "Your expense reports will appear "
                "once you add expenses."
            )

    else:

        st.info(
            "Add a few transactions to unlock your reports."
        )


# ==================================================
# 14. FOOTER
# ==================================================

st.divider()

st.caption(
    "Bloom Money Tracker · 2027 edition · Your account data is protected by Supabase row-level security."
)
