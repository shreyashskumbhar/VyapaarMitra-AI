"""
app.py — VyapaarMitra-AI Streamlit Entry Point

Run with:
    cd frontend
    streamlit run app.py

This file configures the page, renders the landing screen, and shows
backend connection status. Navigation is handled by a sidebar radio menu;
page files in pages/ will replace the "coming soon" stubs as they are added.
"""

import streamlit as st
import api_client

# ---------------------------------------------------------------------------
# Page configuration — must be the first Streamlit call in the script
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="VyapaarMitra AI",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Sidebar — navigation + backend status
# ---------------------------------------------------------------------------
with st.sidebar:
    st.title("🛒 VyapaarMitra AI")
    st.caption("Business management for street vendors")

    st.divider()

    page = st.radio(
        "Navigate",
        options=[
            "🏠 Home",
            "📊 Dashboard",
            "📦 Products",
            "💰 Sales",
            "🧾 Expenses",
            "🏪 Inventory",
            "🤖 AI Assistant",
        ],
        label_visibility="visible",
    )

    st.divider()

    # --- Backend connection status -------------------------------------------
    st.subheader("Backend Status")

    health = api_client.check_health()

    if "error" in health:
        st.error("🔴 Backend unreachable")
        st.caption(health["error"])
    else:
        st.success("🟢 Backend connected")

# ---------------------------------------------------------------------------
# Main content area — render based on sidebar selection
# ---------------------------------------------------------------------------

if page == "🏠 Home":
    st.title("Welcome to VyapaarMitra AI 🛒")
    st.subheader("Smart business management for every street vendor")

    st.markdown(
        """
        VyapaarMitra AI helps you run your business better — track your products,
        record sales, manage expenses, monitor inventory, and get AI-powered
        insights, all in one place.
        """
    )

    st.divider()

    # Quick-navigation cards
    col1, col2, col3 = st.columns(3)

    with col1:
        st.info("**📊 Dashboard**\n\nView today's revenue, profits and overall business performance.")
        st.info("**📦 Products**\n\nAdd, view and update your product catalogue.")

    with col2:
        st.info("**💰 Sales**\n\nRecord new sales and browse your complete sales history.")
        st.info("**🧾 Expenses**\n\nLog business expenses and track where your money goes.")

    with col3:
        st.info("**🏪 Inventory**\n\nMonitor stock levels, stock value and low-stock alerts.")
        st.info("**🤖 AI Assistant**\n\nManage products, sales, expenses, and inventory through a command-based chat interface.")

    st.divider()

    if "error" in health:
        st.warning(
            "⚠️ **The backend is currently unavailable.** "
            "Please start the FastAPI server before using this application.\n\n"
            "```\nuvicorn main:app --reload\n```\n"
            "Run that command from the project root folder."
        )
    else:
        st.success("✅ Backend is running. Use the sidebar to get started.")

elif page == "📊 Dashboard":
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "pages"))
    st.session_state["_dashboard_called_by_app"] = True
    import importlib
    dashboard = importlib.import_module("1_Dashboard")
    dashboard.show()

elif page == "📦 Products":
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "pages"))
    st.session_state["_products_called_by_app"] = True
    import importlib
    products = importlib.import_module("2_Products")
    products.show()

elif page == "💰 Sales":
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "pages"))
    st.session_state["_sales_called_by_app"] = True
    import importlib
    sales = importlib.import_module("3_Sales")
    sales.show()

elif page == "🧾 Expenses":
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "pages"))
    st.session_state["_expenses_called_by_app"] = True
    import importlib
    expenses = importlib.import_module("4_Expenses")
    expenses.show()

elif page == "🏪 Inventory":
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "pages"))
    st.session_state["_inventory_called_by_app"] = True
    import importlib
    inventory = importlib.import_module("5_Inventory")
    inventory.show()

elif page == "🤖 AI Assistant":
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "pages"))
    st.session_state["_ai_assistant_called_by_app"] = True
    import importlib
    ai_assistant = importlib.import_module("6_AI_Assistant")
    ai_assistant.show()

else:
    # All pages are now implemented — this branch handles unexpected selections
    st.title(page)
    st.info("🚧 This page is not yet available.")
