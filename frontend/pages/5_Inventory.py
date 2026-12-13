"""
5_Inventory.py — VyapaarMitra-AI Inventory Management

Displays stock levels, values and status for all products.
Uses: get_inventory() from api_client.

Inventory fields (from GET /inventory):
    id, name, quantity, selling_price, cost_price, stock_value, stock_status
stock_status values: "In Stock" | "Low Stock" | "Out of Stock"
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


STATUS_ICON = {
    "In Stock":     "🟢",
    "Low Stock":    "🟡",
    "Out of Stock": "🔴",
}


# ---------------------------------------------------------------------------
# Main render function
# ---------------------------------------------------------------------------

def show():
    st.title("🏪 Inventory Management")
    st.divider()

    if st.button("🔄 Refresh"):
        st.rerun()

    with st.spinner("Loading inventory..."):
        result = api_client.get_inventory()

    if "error" in result:
        st.error(f"Could not load inventory: {result['error']}")
        return

    if not result:
        st.info("No products in inventory yet. Add products from the **Products** page.")
        return

    # -----------------------------------------------------------------------
    # Summary metrics
    # -----------------------------------------------------------------------
    total_units    = sum(item["quantity"]    for item in result)
    total_value    = sum(item["stock_value"] for item in result)
    low_stock      = sum(1 for item in result if item["stock_status"] == "Low Stock")
    out_of_stock   = sum(1 for item in result if item["stock_status"] == "Out of Stock")
    total_products = len(result)

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Products",           total_products)
    m2.metric("Total Units",        total_units)
    m3.metric("Total Stock Value",  rupees(total_value))
    m4.metric("Low Stock",          low_stock)
    m5.metric("Out of Stock",       out_of_stock)

    st.divider()

    # -----------------------------------------------------------------------
    # Inventory table
    # -----------------------------------------------------------------------
    st.subheader("📦 Product Stock Details")

    rows = []
    for item in result:
        icon = STATUS_ICON.get(item["stock_status"], "")
        rows.append({
            "ID":            item["id"],
            "Name":          item["name"],
            "Quantity":      item["quantity"],
            "Selling Price": rupees(item["selling_price"]),
            "Cost Price":    rupees(item["cost_price"]),
            "Stock Value":   rupees(item["stock_value"]),
            "Status":        f"{icon} {item['stock_status']}",
        })

    st.dataframe(rows, use_container_width=True, hide_index=True)


# ---------------------------------------------------------------------------
# Standalone entry point
# ---------------------------------------------------------------------------
_imported_by_app = st.session_state.get("_inventory_called_by_app", False)

if not _imported_by_app:
    try:
        st.set_page_config(
            page_title="Inventory — VyapaarMitra AI",
            page_icon="🏪",
            layout="wide",
        )
    except Exception:
        pass
    show()
