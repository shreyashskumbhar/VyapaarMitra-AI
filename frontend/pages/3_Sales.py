"""
3_Sales.py — VyapaarMitra-AI Sales Management

Allows vendors to record new sales and view sales history.
Uses: get_products(), record_sale(), get_sales() from api_client.

Sales history fields (from GET /sales):
    id, product_name, quantity, selling_price, cost_price,
    total_revenue, total_cost, gross_profit, sale_date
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
    st.title("💰 Sales Management")
    st.divider()

    tab_record, tab_history = st.tabs(["🧾 Record Sale", "📋 Sales History"])

    # -----------------------------------------------------------------------
    # TAB 1 — Record Sale
    # -----------------------------------------------------------------------
    with tab_record:
        st.subheader("Record a New Sale")

        # Load available products for the dropdown
        products_result = api_client.get_products()

        if "error" in products_result:
            st.error(f"Could not load products: {products_result['error']}")
            return

        # Filter to in-stock products only (quantity > 0)
        in_stock = [p for p in products_result if p["quantity"] > 0]

        if not in_stock:
            st.warning("No products are currently in stock. Please add stock before recording a sale.")
        else:
            # Build label → product map
            product_map = {
                f"{p['name']}  (Stock: {p['quantity']}, Price: {rupees(p['selling_price'])})": p
                for p in in_stock
            }

            selected_label = st.selectbox("Select Product", options=list(product_map.keys()))
            selected = product_map[selected_label]

            # Show current selling price as reference
            st.caption(
                f"Selling Price: **{rupees(selected['selling_price'])}** · "
                f"Available Stock: **{selected['quantity']}** units"
            )

            with st.form("record_sale_form"):
                quantity = st.number_input(
                    "Quantity to Sell",
                    min_value=1,
                    max_value=int(selected["quantity"]),
                    step=1,
                    value=1,
                )

                # Live estimated revenue display inside the form
                estimated_revenue = float(selected["selling_price"]) * quantity
                st.info(f"Estimated Revenue: **{rupees(estimated_revenue)}**")

                submitted = st.form_submit_button("Record Sale")

            if submitted:
                result = api_client.record_sale({
                    "product_id": int(selected["id"]),
                    "quantity":   int(quantity),
                })

                if "error" in result:
                    st.error(f"Sale failed: {result['error']}")
                else:
                    st.success(
                        f"✅ Sale recorded! "
                        f"**{result['product']}** × {result['quantity_sold']} unit(s) — "
                        f"Revenue: {rupees(result['total_revenue'])} · "
                        f"Gross Profit: {rupees(result['gross_profit'])} · "
                        f"Remaining Stock: {result['remaining_stock']}"
                    )
                    st.rerun()

    # -----------------------------------------------------------------------
    # TAB 2 — Sales History
    # -----------------------------------------------------------------------
    with tab_history:
        if st.button("🔄 Refresh", key="refresh_sales"):
            st.rerun()

        sales_result = api_client.get_sales()

        if "error" in sales_result:
            st.error(f"Could not load sales history: {sales_result['error']}")
        elif not sales_result:
            st.info("No sales recorded yet.")
        else:
            rows = []
            for s in sales_result:
                rows.append({
                    "ID":            s["id"],
                    "Product":       s["product_name"],
                    "Qty":           s["quantity"],
                    "Selling Price": rupees(s["selling_price"]),
                    "Cost Price":    rupees(s["cost_price"]),
                    "Revenue":       rupees(s["total_revenue"]),
                    "Cost":          rupees(s["total_cost"]),
                    "Gross Profit":  rupees(s["gross_profit"]),
                    "Date":          s["sale_date"],
                })
            st.dataframe(rows, use_container_width=True, hide_index=True)

            # Summary totals
            st.divider()
            total_revenue = sum(s["total_revenue"] for s in sales_result)
            total_profit  = sum(s["gross_profit"]  for s in sales_result)
            c1, c2, c3 = st.columns(3)
            c1.metric("Total Transactions", len(sales_result))
            c2.metric("Total Revenue",      rupees(total_revenue))
            c3.metric("Total Gross Profit", rupees(total_profit))


# ---------------------------------------------------------------------------
# Standalone entry point
# ---------------------------------------------------------------------------
_imported_by_app = st.session_state.get("_sales_called_by_app", False)

if not _imported_by_app:
    try:
        st.set_page_config(
            page_title="Sales — VyapaarMitra AI",
            page_icon="💰",
            layout="wide",
        )
    except Exception:
        pass
    show()
