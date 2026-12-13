"""
1_Dashboard.py — VyapaarMitra-AI Business Dashboard

Displays today's and overall business analytics fetched from GET /analytics.
All monetary values are formatted in Indian Rupees (₹).

Can be run directly by Streamlit's multi-page system, or called via show()
from app.py's radio-based navigation.
"""

import streamlit as st
import sys
import os

# Allow imports from the parent frontend/ directory when run standalone
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import api_client


# ---------------------------------------------------------------------------
# Helpers (module-level — available whether called via show() or standalone)
# ---------------------------------------------------------------------------

def rupees(value) -> str:
    """Format a numeric value as Indian Rupees."""
    return f"₹{float(value):,.2f}"


def safe(data: dict, key: str, default=0):
    """Return data[key] if present and not None, else default."""
    value = data.get(key, default)
    return value if value is not None else default


# ---------------------------------------------------------------------------
# Main render function — called by app.py navigation or run standalone
# ---------------------------------------------------------------------------

def show():
    """Render the full dashboard page."""

    st.title("📊 Business Dashboard")

    if st.button("🔄 Refresh"):
        st.rerun()

    st.divider()

    with st.spinner("Loading analytics..."):
        result = api_client.get_analytics()

    if "error" in result:
        st.error(f"Could not load analytics: {result['error']}")
        return

    overall = result.get("overall", {})
    today   = result.get("today",   {})

    # Today's performance
    st.subheader("📅 Today's Performance")

    t1, t2, t3, t4 = st.columns(4)
    t1.metric("Revenue",      rupees(safe(today, "revenue")))
    t2.metric("Gross Profit", rupees(safe(today, "gross_profit")))
    t3.metric("Expenses",     rupees(safe(today, "total_expenses")))

    today_net = safe(today, "net_profit")
    t4.metric(
        "Net Profit",
        rupees(today_net),
        delta=rupees(today_net),
        delta_color="normal",
    )

    st.caption(
        f"Today: {safe(today, 'total_transactions')} transaction(s) · "
        f"{safe(today, 'units_sold')} unit(s) sold"
    )

    st.divider()

    # Overall performance
    st.subheader("📈 Overall Performance")

    o1, o2, o3, o4 = st.columns(4)
    o1.metric("Total Revenue",      rupees(safe(overall, "revenue")))
    o2.metric("Total Gross Profit", rupees(safe(overall, "gross_profit")))
    o3.metric("Total Expenses",     rupees(safe(overall, "total_expenses")))
    o4.metric("Net Profit",         rupees(safe(overall, "net_profit")))

    o5, o6, o7, _ = st.columns(4)
    o5.metric("Units Sold",          safe(overall, "units_sold"))
    o6.metric("Total Transactions",  safe(overall, "total_transactions"))
    o7.metric("Inventory Units",     safe(overall, "inventory_units"))


# ---------------------------------------------------------------------------
# Standalone entry point (Streamlit runs this file directly)
# ---------------------------------------------------------------------------
# Streamlit executes page files top-to-bottom. When this file is the active
# page, __name__ is NOT "__main__" — Streamlit imports it as a module.
# We use a session_state flag so show() runs once whether accessed directly
# or imported by app.py.
#
# app.py imports this module and calls show() explicitly.
# When Streamlit runs this file as a page (not via app.py), the block below
# ensures show() still executes.
_imported_by_app = st.session_state.get("_dashboard_called_by_app", False)

if not _imported_by_app:
    try:
        st.set_page_config(
            page_title="Dashboard — VyapaarMitra AI",
            page_icon="📊",
            layout="wide",
        )
    except Exception:
        pass  # Already set by app.py — safe to ignore
    show()
