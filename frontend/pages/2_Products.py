"""
2_Products.py — VyapaarMitra-AI Product Management

Allows vendors to view, add, and update products.
Uses: get_products(), add_product(), update_product() from api_client.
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


def stock_status(quantity: int) -> str:
    if quantity == 0:
        return "🔴 Out of Stock"
    elif quantity <= 10:
        return "🟡 Low Stock"
    return "🟢 In Stock"


# ---------------------------------------------------------------------------
# Main render function
# ---------------------------------------------------------------------------

def show():
    st.title("📦 Product Management")
    st.divider()

    tab_view, tab_add, tab_update = st.tabs(
        ["📋 View Products", "➕ Add Product", "✏️ Update Product"]
    )

    # -----------------------------------------------------------------------
    # TAB 1 — View Products
    # -----------------------------------------------------------------------
    with tab_view:
        if st.button("🔄 Refresh", key="refresh_products"):
            st.rerun()

        result = api_client.get_products()

        if "error" in result:
            st.error(f"Could not load products: {result['error']}")
        elif not result:
            st.info("No products found. Add your first product using the **Add Product** tab.")
        else:
            rows = []
            for p in result:
                rows.append({
                    "ID":            p["id"],
                    "Name":          p["name"],
                    "Selling Price": rupees(p["selling_price"]),
                    "Cost Price":    rupees(p["cost_price"]),
                    "Quantity":      p["quantity"],
                    "Stock Status":  stock_status(p["quantity"]),
                })
            st.dataframe(rows, use_container_width=True, hide_index=True)

    # -----------------------------------------------------------------------
    # TAB 2 — Add Product
    # -----------------------------------------------------------------------
    with tab_add:
        st.subheader("Add a New Product")

        with st.form("add_product_form", clear_on_submit=True):
            name           = st.text_input("Product Name", max_chars=100)
            selling_price  = st.number_input("Selling Price (₹)", min_value=0.0, step=0.5, format="%.2f")
            cost_price     = st.number_input("Cost Price (₹)",    min_value=0.0, step=0.5, format="%.2f")
            quantity       = st.number_input("Opening Stock",     min_value=0,   step=1)
            submitted      = st.form_submit_button("Add Product")

        if submitted:
            name = name.strip()
            if not name:
                st.error("Product name cannot be empty.")
            else:
                result = api_client.add_product({
                    "name":          name,
                    "selling_price": selling_price,
                    "cost_price":    cost_price,
                    "quantity":      int(quantity),
                })
                if "error" in result:
                    st.error(f"Failed to add product: {result['error']}")
                else:
                    st.success(
                        f"✅ **{result['name']}** added successfully "
                        f"(ID: {result['product_id']})."
                    )

    # -----------------------------------------------------------------------
    # TAB 3 — Update Product
    # -----------------------------------------------------------------------
    with tab_update:
        st.subheader("Update an Existing Product")

        products_result = api_client.get_products()

        if "error" in products_result:
            st.error(f"Could not load products: {products_result['error']}")
        elif not products_result:
            st.info("No products available to update.")
        else:
            # Build a name → product mapping for the selectbox
            product_map = {f"{p['name']} (ID: {p['id']})": p for p in products_result}
            selected_label = st.selectbox("Select Product", options=list(product_map.keys()))
            selected = product_map[selected_label]

            st.caption(
                f"Current values — "
                f"Selling Price: {rupees(selected['selling_price'])} · "
                f"Cost Price: {rupees(selected['cost_price'])} · "
                f"Quantity: {selected['quantity']}"
            )

            with st.form("update_product_form"):
                new_selling_price = st.number_input(
                    "New Selling Price (₹) — leave unchanged to skip",
                    min_value=0.0, step=0.5, format="%.2f",
                    value=float(selected["selling_price"]),
                )
                new_cost_price = st.number_input(
                    "New Cost Price (₹) — leave unchanged to skip",
                    min_value=0.0, step=0.5, format="%.2f",
                    value=float(selected["cost_price"]),
                )
                new_quantity = st.number_input(
                    "New Quantity — leave unchanged to skip",
                    min_value=0, step=1,
                    value=int(selected["quantity"]),
                )
                submitted_update = st.form_submit_button("Update Product")

            if submitted_update:
                # Only send fields that actually changed — never send nulls
                payload = {}
                if new_selling_price != float(selected["selling_price"]):
                    payload["selling_price"] = new_selling_price
                if new_cost_price != float(selected["cost_price"]):
                    payload["cost_price"] = new_cost_price
                if new_quantity != int(selected["quantity"]):
                    payload["quantity"] = int(new_quantity)

                if not payload:
                    st.warning("No changes detected. Adjust at least one field before updating.")
                else:
                    result = api_client.update_product(selected["id"], payload)
                    if "error" in result:
                        st.error(f"Update failed: {result['error']}")
                    else:
                        st.success(
                            f"✅ **{selected['name']}** updated successfully. "
                            f"Changed fields: {', '.join(result.get('updated_fields', payload).keys())}."
                        )
                        st.rerun()


# ---------------------------------------------------------------------------
# Standalone entry point
# ---------------------------------------------------------------------------
_imported_by_app = st.session_state.get("_products_called_by_app", False)

if not _imported_by_app:
    try:
        st.set_page_config(
            page_title="Products — VyapaarMitra AI",
            page_icon="📦",
            layout="wide",
        )
    except Exception:
        pass
    show()
