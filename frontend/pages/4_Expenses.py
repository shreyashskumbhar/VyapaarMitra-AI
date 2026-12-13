"""
4_Expenses.py — VyapaarMitra-AI Expense Management

Allows vendors to log business expenses and view expense history.
Uses: get_expenses(), add_expense() from api_client.

Expense history fields (from GET /expenses):
    id, description, amount, expense_date
"""

import streamlit as st
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import api_client


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def rupees(value) -> str:
    return f"₹{float(value):,.2f}"


# ---------------------------------------------------------------------------
# Main render function
# ---------------------------------------------------------------------------

def show():
    st.title("🧾 Expense Management")
    st.divider()

    tab_add, tab_history = st.tabs(["➕ Add Expense", "📋 Expense History"])

    # -----------------------------------------------------------------------
    # TAB 1 — Add Expense
    # -----------------------------------------------------------------------
    with tab_add:
        st.subheader("Log a Business Expense")

        with st.form("add_expense_form", clear_on_submit=True):
            description = st.text_input("Description", max_chars=200)
            amount      = st.number_input(
                "Amount (₹)",
                min_value=0.01,
                step=1.0,
                format="%.2f",
            )
            submitted = st.form_submit_button("Add Expense")

        if submitted:
            description = description.strip()

            # Client-side validation
            if not description:
                st.error("Description cannot be empty.")
            elif amount <= 0:
                st.error("Amount must be greater than ₹0.")
            else:
                result = api_client.add_expense({
                    "description": description,
                    "amount":      float(amount),
                })
                if "error" in result:
                    st.error(f"Failed to add expense: {result['error']}")
                else:
                    st.success(
                        f"✅ Expense recorded — "
                        f"**{result['description']}**: {rupees(result['amount'])} "
                        f"(ID: {result['expense_id']})"
                    )

    # -----------------------------------------------------------------------
    # TAB 2 — Expense History
    # -----------------------------------------------------------------------
    with tab_history:
        if st.button("🔄 Refresh", key="refresh_expenses"):
            st.rerun()

        result = api_client.get_expenses()

        if "error" in result:
            st.error(f"Could not load expenses: {result['error']}")
        elif not result:
            st.info("No expenses recorded yet.")
        else:
            rows = []
            for e in result:
                rows.append({
                    "ID":          e["id"],
                    "Description": e["description"],
                    "Amount":      rupees(e["amount"]),
                    "Date":        e["expense_date"],
                })
            st.dataframe(rows, use_container_width=True, hide_index=True)

            # Total
            st.divider()
            total = sum(e["amount"] for e in result)
            c1, c2 = st.columns([1, 3])
            c1.metric("Total Expenses", rupees(total))


# ---------------------------------------------------------------------------
# Standalone entry point
# ---------------------------------------------------------------------------
_imported_by_app = st.session_state.get("_expenses_called_by_app", False)

if not _imported_by_app:
    try:
        st.set_page_config(
            page_title="Expenses — VyapaarMitra AI",
            page_icon="🧾",
            layout="wide",
        )
    except Exception:
        pass
    show()
