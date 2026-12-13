"""
6_AI_Assistant.py — VyapaarMitra-AI Native Business Assistant

A command-based business assistant built with Streamlit native chat components.
It provides a conversational interface over the existing FastAPI backend through
api_client.py.

This is NOT an LLM-powered chatbot. It is a structured command dispatcher that
maps typed commands to backend API calls and formats the results for display.

Supported commands
------------------
  help                               — Show available commands
  products                           — List all products
  add product | Name | sell | cost | qty
  update product | ID | field=value [field=value ...]
  sales                              — List recent sales
  record sale | product_id | qty     — Record a sale
  expenses                           — List recent expenses
  add expense | Description | amount
  inventory                          — Show inventory with stock status
  analytics                          — Show business analytics summary
  today                              — Show today's performance snapshot
  clear                              — Clear conversation history
"""

import os
import sys
import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import api_client


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------

def _inr(value) -> str:
    """Format a numeric value as Indian Rupees."""
    try:
        return f"₹{float(value):,.2f}"
    except (TypeError, ValueError):
        return f"₹{value}"


def _pct(value) -> str:
    try:
        return f"{float(value):.1f}%"
    except (TypeError, ValueError):
        return str(value)


# ---------------------------------------------------------------------------
# Response renderers — each returns a markdown string
# ---------------------------------------------------------------------------

def _render_products(products: list) -> str:
    if not products:
        return "📦 No products found. Use `add product` to add your first product."
    lines = ["**📦 Product Catalogue**\n"]
    lines.append("| ID | Name | Sell Price | Cost Price | Stock |")
    lines.append("|----|------|-----------|-----------|-------|")
    for p in products:
        lines.append(
            f"| {p.get('id', '?')} "
            f"| {p.get('name', '?')} "
            f"| {_inr(p.get('selling_price', 0))} "
            f"| {_inr(p.get('cost_price', 0))} "
            f"| {p.get('quantity', 0)} units |"
        )
    return "\n".join(lines)


def _render_sales(sales: list) -> str:
    if not sales:
        return "💰 No sales recorded yet. Use `record sale` to log your first sale."
    lines = ["**💰 Sales History** (most recent first)\n"]
    lines.append("| ID | Product | Qty | Revenue | Gross Profit | Date |")
    lines.append("|----|---------|-----|---------|-------------|------|")
    for s in sales[:20]:   # cap at 20 rows to avoid overwhelming the chat
        lines.append(
            f"| {s.get('id', '?')} "
            f"| {s.get('product_name', '?')} "
            f"| {s.get('quantity', '?')} "
            f"| {_inr(s.get('total_revenue', 0))} "
            f"| {_inr(s.get('gross_profit', 0))} "
            f"| {str(s.get('sale_date', ''))[:10]} |"
        )
    if len(sales) > 20:
        lines.append(f"\n*Showing 20 of {len(sales)} sales.*")
    return "\n".join(lines)


def _render_expenses(expenses: list) -> str:
    if not expenses:
        return "🧾 No expenses recorded yet. Use `add expense` to log your first expense."
    lines = ["**🧾 Expense History** (most recent first)\n"]
    lines.append("| ID | Description | Amount | Date |")
    lines.append("|----|------------|--------|------|")
    for e in expenses[:20]:
        lines.append(
            f"| {e.get('id', '?')} "
            f"| {e.get('description', '?')} "
            f"| {_inr(e.get('amount', 0))} "
            f"| {str(e.get('expense_date', ''))[:10]} |"
        )
    if len(expenses) > 20:
        lines.append(f"\n*Showing 20 of {len(expenses)} expenses.*")
    return "\n".join(lines)


def _render_inventory(inventory: list) -> str:
    if not inventory:
        return "🏪 Inventory is empty."
    lines = ["**🏪 Inventory**\n"]
    lines.append("| ID | Name | Stock | Sell Price | Stock Value | Status |")
    lines.append("|----|------|-------|-----------|------------|--------|")
    for item in inventory:
        status = item.get("stock_status", "?")
        status_icon = {"In Stock": "✅", "Low Stock": "⚠️", "Out of Stock": "❌"}.get(status, "")
        lines.append(
            f"| {item.get('id', '?')} "
            f"| {item.get('name', '?')} "
            f"| {item.get('quantity', 0)} "
            f"| {_inr(item.get('selling_price', 0))} "
            f"| {_inr(item.get('stock_value', 0))} "
            f"| {status_icon} {status} |"
        )
    return "\n".join(lines)


def _render_analytics(data: dict) -> str:
    overall = data.get("overall", {})
    today = data.get("today", {})
    lines = ["**📊 Business Analytics**\n"]

    lines.append("### Today's Performance")
    lines.append(f"- Revenue: **{_inr(today.get('revenue', 0))}**")
    lines.append(f"- Gross Profit: **{_inr(today.get('gross_profit', 0))}**")
    lines.append(f"- Expenses: **{_inr(today.get('total_expenses', 0))}**")
    lines.append(f"- Net Profit: **{_inr(today.get('net_profit', 0))}**")
    lines.append(f"- Transactions: **{today.get('total_transactions', 0)}**")
    lines.append(f"- Units Sold: **{today.get('units_sold', 0)}**")

    lines.append("\n### All-Time Performance")
    lines.append(f"- Revenue: **{_inr(overall.get('revenue', 0))}**")
    lines.append(f"- Gross Profit: **{_inr(overall.get('gross_profit', 0))}**")
    lines.append(f"- Total Expenses: **{_inr(overall.get('total_expenses', 0))}**")
    lines.append(f"- Net Profit: **{_inr(overall.get('net_profit', 0))}**")
    lines.append(f"- Total Transactions: **{overall.get('total_transactions', 0)}**")
    lines.append(f"- Units Sold: **{overall.get('units_sold', 0)}**")
    lines.append(f"- Inventory Units: **{overall.get('inventory_units', 0)}**")

    return "\n".join(lines)


def _render_today(data: dict) -> str:
    today = data.get("today", {})
    lines = ["**🌅 Today's Snapshot**\n"]
    lines.append(f"- Revenue: **{_inr(today.get('revenue', 0))}**")
    lines.append(f"- Gross Profit: **{_inr(today.get('gross_profit', 0))}**")
    lines.append(f"- Expenses: **{_inr(today.get('total_expenses', 0))}**")
    lines.append(f"- Net Profit: **{_inr(today.get('net_profit', 0))}**")
    lines.append(f"- Transactions: **{today.get('total_transactions', 0)}**")
    lines.append(f"- Units Sold: **{today.get('units_sold', 0)}**")
    return "\n".join(lines)


HELP_TEXT = (
    "**🤖 VyapaarMitra AI Assistant — Commands**\n\n"
    "- `help` — Show this help message\n"
    "- `products` — List all products\n"
    "- `add product | Name | selling_price | cost_price | quantity` — Add a new product\n"
    "- `update product | ID | selling_price=VALUE cost_price=VALUE` — Update a product\n"
    "- `sales` — View sales history\n"
    "- `record sale | product_id | quantity` — Record a sale\n"
    "- `expenses` — View expense history\n"
    "- `add expense | Description | amount` — Log a new expense\n"
    "- `inventory` — View inventory with stock status\n"
    "- `analytics` — Full business analytics\n"
    "- `today` — Today's performance snapshot\n"
    "- `clear` — Clear this conversation\n"
    "- `confirm` — Confirm a pending write operation\n"
    "- `cancel` — Cancel a pending write operation\n\n"
    "**Examples**\n\n"
    "- `add product | Samosa | 15 | 8 | 50`\n"
    "- `update product | 3 | selling_price=18 cost_price=7`\n"
    "- `record sale | 3 | 2`\n"
    "- `add expense | Shop rent | 500`\n\n"
    "*This assistant runs commands against your live business data. It is not an AI chatbot.*"
)


# ---------------------------------------------------------------------------
# Input validation helpers
# ---------------------------------------------------------------------------

def _parse_float(raw: str, label: str) -> tuple[float | None, str | None]:
    """Parse raw string to float; return (value, None) or (None, error_msg)."""
    try:
        v = float(raw.strip())
        if v < 0:
            return None, f"{label} must be non-negative (got {v})."
        return v, None
    except ValueError:
        return None, f"{label} must be a number (got '{raw.strip()}')."


def _parse_positive_float(raw: str, label: str) -> tuple[float | None, str | None]:
    v, err = _parse_float(raw, label)
    if err or v is None:
        return None, err or f"Invalid {label}."
    if v <= 0:
        return None, f"{label} must be greater than zero (got {v})."
    return v, None


def _parse_non_negative_int(raw: str, label: str) -> tuple[int | None, str | None]:
    try:
        v = int(raw.strip())
        if v < 0:
            return None, f"{label} must be non-negative (got {v})."
        return v, None
    except ValueError:
        return None, f"{label} must be a whole number (got '{raw.strip()}')."


def _parse_positive_int(raw: str, label: str) -> tuple[int | None, str | None]:
    v, err = _parse_non_negative_int(raw, label)
    if err or v is None:
        return None, err or f"Invalid {label}."
    if v <= 0:
        return None, f"{label} must be greater than zero (got {v})."
    return v, None


# ---------------------------------------------------------------------------
# Command handlers — each returns (response_text: str, is_error: bool)
# ---------------------------------------------------------------------------

def _handle_products() -> tuple[str, bool]:
    result = api_client.get_products()
    if isinstance(result, dict) and "error" in result:
        return f"❌ Could not fetch products: {result['error']}", True
    if not isinstance(result, list):
        return "❌ Unexpected response from server.", True
    return _render_products(result), False


def _handle_add_product(parts: list[str]) -> tuple[str, bool]:
    # Expected: add product | Name | sell | cost | qty
    # Validates inputs then stages a pending operation — does NOT call the API.
    if len(parts) < 5:
        return (
            "❌ Not enough arguments.\n\n"
            "Usage: `add product | Name | selling_price | cost_price | quantity`\n"
            "Example: `add product | Samosa | 15 | 8 | 50`",
            True,
        )
    name = parts[1].strip()
    if not name:
        return "❌ Product name cannot be empty.", True
    if len(name) > 100:
        return f"❌ Product name is too long ({len(name)} chars). Maximum is 100.", True

    sell_price, err = _parse_float(parts[2], "Selling price")
    if err:
        return f"❌ {err}", True
    cost_price, err = _parse_float(parts[3], "Cost price")
    if err:
        return f"❌ {err}", True
    qty, err = _parse_non_negative_int(parts[4], "Quantity")
    if err:
        return f"❌ {err}", True

    # All inputs valid — stage the operation, do NOT call the API yet
    summary = (
        f"➕ **Add Product** — pending confirmation\n"
        f"- Name: **{name}**\n"
        f"- Selling Price: **{_inr(sell_price)}**\n"
        f"- Cost Price: **{_inr(cost_price)}**\n"
        f"- Quantity: **{qty} units**\n\n"
        "Type `confirm` to proceed or `cancel` to discard."
    )
    st.session_state.pending_op = {
        "kind": "add_product",
        "payload": {
            "name": name,
            "selling_price": sell_price,
            "cost_price": cost_price,
            "quantity": qty,
        },
        "summary": summary,
    }
    return summary, False


def _handle_update_product(parts: list[str]) -> tuple[str, bool]:
    # Expected: update product | ID | field=value [field=value ...]
    # Validates inputs then stages a pending operation — does NOT call the API.
    if len(parts) < 3:
        return (
            "❌ Not enough arguments.\n\n"
            "Usage: `update product | ID | field=value [field=value ...]`\n"
            "Allowed fields: `selling_price`, `cost_price`, `quantity`\n"
            "Example: `update product | 3 | selling_price=18`",
            True,
        )
    pid, err = _parse_positive_int(parts[1], "Product ID")
    if err or pid is None:
        return f"❌ {err or 'Invalid Product ID.'}", True

    allowed = {"selling_price", "cost_price", "quantity"}
    updates: dict = {}
    errors: list[str] = []

    for token in parts[2:]:
        token = token.strip()
        if not token:
            continue
        if "=" not in token:
            errors.append(f"Could not parse '{token}' — expected format is field=value.")
            continue
        field, _, raw_val = token.partition("=")
        field = field.strip()
        raw_val = raw_val.strip()
        if field not in allowed:
            errors.append(f"Unknown field '{field}'. Allowed: {', '.join(sorted(allowed))}.")
            continue
        if field == "quantity":
            v, verr = _parse_non_negative_int(raw_val, field)
        else:
            v, verr = _parse_float(raw_val, field)
        if verr:
            errors.append(verr)
        else:
            updates[field] = v

    if errors:
        return "❌ " + "\n".join(errors), True
    if not updates:
        return "❌ No valid fields to update. Allowed: selling_price, cost_price, quantity.", True

    # All inputs valid — stage the operation, do NOT call the API yet
    field_lines = "\n".join(
        f"  - {k}: {_inr(v) if 'price' in k else v}"
        for k, v in updates.items()
    )
    summary = (
        f"✏️ **Update Product #{pid}** — pending confirmation\n"
        f"Fields to change:\n{field_lines}\n\n"
        "Type `confirm` to proceed or `cancel` to discard."
    )
    st.session_state.pending_op = {
        "kind": "update_product",
        "payload": {"product_id": pid, "updates": updates},
        "summary": summary,
    }
    return summary, False


def _handle_sales() -> tuple[str, bool]:
    result = api_client.get_sales()
    if isinstance(result, dict) and "error" in result:
        return f"❌ Could not fetch sales: {result['error']}", True
    if not isinstance(result, list):
        return "❌ Unexpected response from server.", True
    return _render_sales(result), False


def _handle_record_sale(parts: list[str]) -> tuple[str, bool]:
    # Expected: record sale | product_id | quantity
    # Validates inputs + live stock, then stages a pending operation.
    if len(parts) < 3:
        return (
            "❌ Not enough arguments.\n\n"
            "Usage: `record sale | product_id | quantity`\n"
            "Example: `record sale | 3 | 2`",
            True,
        )
    pid, err = _parse_positive_int(parts[1], "Product ID")
    if err or pid is None:
        return f"❌ {err or 'Invalid Product ID.'}", True
    qty, err = _parse_positive_int(parts[2], "Quantity")
    if err or qty is None:
        return f"❌ {err or 'Invalid Quantity.'}", True

    # Live stock check before staging
    inventory = api_client.get_inventory()
    if isinstance(inventory, dict) and "error" in inventory:
        return f"❌ Could not check stock: {inventory['error']}", True
    if not isinstance(inventory, list):
        return "❌ Unexpected inventory response from server.", True

    product_name = f"Product #{pid}"
    found = False
    for item in inventory:
        if item.get("id") == pid:
            found = True
            product_name = item.get("name", product_name)
            available = item.get("quantity", 0)
            if qty > available:
                return (
                    f"❌ Insufficient stock for **{product_name}** (ID {pid}).\n"
                    f"- Requested: **{qty}** units\n"
                    f"- Available: **{available}** units",
                    True,
                )
            break
    if not found:
        return f"❌ Product with ID {pid} not found in inventory.", True

    # All checks passed — stage the operation, do NOT call the API yet
    summary = (
        f"💰 **Record Sale** — pending confirmation\n"
        f"- Product: **{product_name}** (ID {pid})\n"
        f"- Quantity: **{qty} units**\n\n"
        "Type `confirm` to proceed or `cancel` to discard."
    )
    st.session_state.pending_op = {
        "kind": "record_sale",
        "payload": {"product_id": pid, "quantity": qty},
        "summary": summary,
    }
    return summary, False


def _handle_expenses() -> tuple[str, bool]:
    result = api_client.get_expenses()
    if isinstance(result, dict) and "error" in result:
        return f"❌ Could not fetch expenses: {result['error']}", True
    if not isinstance(result, list):
        return "❌ Unexpected response from server.", True
    return _render_expenses(result), False


def _handle_add_expense(parts: list[str]) -> tuple[str, bool]:
    # Expected: add expense | Description | amount
    # Validates inputs then stages a pending operation — does NOT call the API.
    if len(parts) < 3:
        return (
            "❌ Not enough arguments.\n\n"
            "Usage: `add expense | Description | amount`\n"
            "Example: `add expense | Shop rent | 500`",
            True,
        )
    description = parts[1].strip()
    if not description:
        return "❌ Expense description cannot be empty.", True
    if len(description) > 200:
        return f"❌ Description is too long ({len(description)} chars). Maximum is 200.", True

    amount, err = _parse_positive_float(parts[2], "Amount")
    if err or amount is None:
        return f"❌ {err or 'Invalid Amount.'}", True

    # All inputs valid — stage the operation, do NOT call the API yet
    summary = (
        f"🧾 **Add Expense** — pending confirmation\n"
        f"- Description: **{description}**\n"
        f"- Amount: **{_inr(amount)}**\n\n"
        "Type `confirm` to proceed or `cancel` to discard."
    )
    st.session_state.pending_op = {
        "kind": "add_expense",
        "payload": {"description": description, "amount": amount},
        "summary": summary,
    }
    return summary, False


def _handle_inventory() -> tuple[str, bool]:
    result = api_client.get_inventory()
    if isinstance(result, dict) and "error" in result:
        return f"❌ Could not fetch inventory: {result['error']}", True
    if not isinstance(result, list):
        return "❌ Unexpected response from server.", True
    return _render_inventory(result), False


def _handle_analytics() -> tuple[str, bool]:
    result = api_client.get_analytics()
    if isinstance(result, dict) and "error" in result:
        return f"❌ Could not fetch analytics: {result['error']}", True
    if not isinstance(result, dict):
        return "❌ Unexpected response from server.", True
    return _render_analytics(result), False


def _handle_today() -> tuple[str, bool]:
    result = api_client.get_analytics()
    if isinstance(result, dict) and "error" in result:
        return f"❌ Could not fetch analytics: {result['error']}", True
    if not isinstance(result, dict):
        return "❌ Unexpected response from server.", True
    return _render_today(result), False


# ---------------------------------------------------------------------------
# Pending-operation executor
# ---------------------------------------------------------------------------

_WRITE_COMMANDS = frozenset({
    "add product", "new product", "create product",
    "update product", "edit product", "change product",
    "record sale", "new sale", "sell",
    "add expense", "new expense", "log expense",
})


def _execute_pending() -> tuple[str, bool]:
    """
    Execute the operation stored in st.session_state.pending_op exactly once.

    The pending_op is cleared from session_state BEFORE the API call so that
    even if Streamlit reruns during the request the operation cannot fire twice.
    Returns (response_text, is_error).
    """
    op = st.session_state.pop("pending_op", None)
    if op is None:
        return "❌ No pending operation to confirm.", True

    kind = op["kind"]
    payload = op["payload"]

    if kind == "add_product":
        result = api_client.add_product(payload)
        if not isinstance(result, dict):
            return "❌ Unexpected response from server.", True
        if "error" in result:
            return f"❌ Could not add product: {result['error']}", True
        return (
            f"✅ Product added successfully!\n"
            f"- **ID:** {result.get('product_id', '?')}\n"
            f"- **Name:** {result.get('name', payload.get('name', '?'))}\n"
            f"- **Selling Price:** {_inr(payload.get('selling_price', 0))}\n"
            f"- **Cost Price:** {_inr(payload.get('cost_price', 0))}\n"
            f"- **Quantity:** {payload.get('quantity', 0)} units",
            False,
        )

    if kind == "update_product":
        pid = payload["product_id"]
        updates = payload["updates"]
        result = api_client.update_product(pid, updates)
        if not isinstance(result, dict):
            return "❌ Unexpected response from server.", True
        if "error" in result:
            return f"❌ Could not update product: {result['error']}", True
        updated = result.get("updated_fields", updates)
        field_lines = "\n".join(
            f"  - {k}: {_inr(v) if 'price' in k else v}"
            for k, v in updated.items()
        )
        return (
            f"✅ Product #{pid} updated successfully!\n"
            f"Updated fields:\n{field_lines}",
            False,
        )

    if kind == "record_sale":
        # Re-fetch inventory for a final stock check immediately before writing
        inventory = api_client.get_inventory()
        if isinstance(inventory, dict) and "error" in inventory:
            return f"❌ Could not verify stock before sale: {inventory['error']}", True
        if not isinstance(inventory, list):
            return "❌ Unexpected inventory response from server.", True
        pid = payload["product_id"]
        qty = payload["quantity"]
        found = False
        for item in inventory:
            if item.get("id") == pid:
                found = True
                available = item.get("quantity", 0)
                if qty > available:
                    return (
                        f"❌ Stock changed before confirmation — sale cancelled.\n"
                        f"- Requested: **{qty}** units\n"
                        f"- Now available: **{available}** units",
                        True,
                    )
                break
        if not found:
            return f"❌ Product with ID {pid} no longer exists in inventory.", True
        result = api_client.record_sale(payload)
        if not isinstance(result, dict):
            return "❌ Unexpected response from server.", True
        if "error" in result:
            return f"❌ Could not record sale: {result['error']}", True
        return (
            f"✅ Sale recorded!\n"
            f"- **Sale ID:** {result.get('sale_id', '?')}\n"
            f"- **Product:** {result.get('product', '?')}\n"
            f"- **Quantity Sold:** {result.get('quantity_sold', payload.get('quantity', '?'))}\n"
            f"- **Total Revenue:** {_inr(result.get('total_revenue', 0))}\n"
            f"- **Gross Profit:** {_inr(result.get('gross_profit', 0))}\n"
            f"- **Remaining Stock:** {result.get('remaining_stock', '?')} units",
            False,
        )

    if kind == "add_expense":
        result = api_client.add_expense(payload)
        if not isinstance(result, dict):
            return "❌ Unexpected response from server.", True
        if "error" in result:
            return f"❌ Could not add expense: {result['error']}", True
        return (
            f"✅ Expense logged!\n"
            f"- **ID:** {result.get('expense_id', '?')}\n"
            f"- **Description:** {result.get('description', payload.get('description', '?'))}\n"
            f"- **Amount:** {_inr(result.get('amount', payload.get('amount', 0)))}",
            False,
        )

    return f"❌ Unknown operation kind: `{kind}`.", True


# ---------------------------------------------------------------------------
# Command dispatcher
# ---------------------------------------------------------------------------

def _dispatch(raw: str) -> tuple[str, bool]:
    """
    Parse a raw user input string and dispatch to the correct handler.

    Confirmation state machine
    --------------------------
    pending_op is None by default (set in _init_session).

    1. Write command received → handler validates inputs, stores pending_op,
       returns a summary asking for confirm/cancel. API is NOT called.
    2. User types 'confirm' → _execute_pending() pops pending_op (preventing
       double execution), calls the API exactly once, returns the result.
    3. User types 'cancel'  → pending_op is cleared, operation discarded.
    4. Another write command while pending_op is set → rejected with an error.
    5. Read commands and 'clear' work normally regardless of pending state.

    Returns (response_text, is_error).
    """
    stripped = raw.strip()
    if not stripped:
        return "Please type a command. Type `help` to see what's available.", False

    # --- confirm / cancel handled before pipe-splitting ----------------------
    if stripped.lower() == "confirm":
        if st.session_state.get("pending_op") is None:
            return "❌ There is no pending operation to confirm.", True
        return _execute_pending()

    if stripped.lower() == "cancel":
        if st.session_state.get("pending_op") is None:
            return "ℹ️ There is no pending operation to cancel.", False
        st.session_state.pending_op = None
        return "🚫 Operation cancelled. Nothing was changed.", False

    # Pipe-split for structured commands; normalise first segment to lowercase
    parts = [p.strip() for p in stripped.split("|")]
    command = parts[0].lower()

    # --- reject a new write command if one is already pending ----------------
    if command in _WRITE_COMMANDS and st.session_state.get("pending_op") is not None:
        pending_kind = st.session_state.pending_op.get("kind", "operation")
        return (
            f"⚠️ You have a pending **{pending_kind.replace('_', ' ')}** waiting for confirmation.\n\n"
            "Type `confirm` to execute it or `cancel` to discard it before starting a new operation.",
            True,
        )

    if command in ("help", "?", "h"):
        return HELP_TEXT, False

    if command in ("products", "product", "catalogue", "catalog"):
        return _handle_products()

    if command in ("add product", "new product", "create product"):
        return _handle_add_product(parts)

    if command in ("update product", "edit product", "change product"):
        return _handle_update_product(parts)

    if command in ("sales", "sale", "transactions"):
        return _handle_sales()

    if command in ("record sale", "new sale", "sell"):
        return _handle_record_sale(parts)

    if command in ("expenses", "expense", "costs"):
        return _handle_expenses()

    if command in ("add expense", "new expense", "log expense"):
        return _handle_add_expense(parts)

    if command in ("inventory", "stock"):
        return _handle_inventory()

    if command in ("analytics", "stats", "report", "summary"):
        return _handle_analytics()

    if command in ("today", "today's summary", "daily"):
        return _handle_today()

    if command in ("clear", "cls", "reset"):
        # Handled by caller — signal with a sentinel
        return "__clear__", False

    return (
        f"❓ Unknown command: `{parts[0]}`\n\n"
        "Type `help` to see all available commands.",
        True,
    )


# ---------------------------------------------------------------------------
# Session-state helpers
# ---------------------------------------------------------------------------

def _init_session() -> None:
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "chat_welcome_shown" not in st.session_state:
        st.session_state.chat_welcome_shown = False
    if "pending_op" not in st.session_state:
        st.session_state.pending_op = None


def _add_message(role: str, content: str) -> None:
    st.session_state.chat_history.append({"role": role, "content": content})


# ---------------------------------------------------------------------------
# Main render function
# ---------------------------------------------------------------------------

WELCOME_MESSAGE = """\
👋 **Welcome to VyapaarMitra AI Assistant!**

I can help you manage your business — view products, record sales, log expenses,
check inventory, and see analytics, all from this chat.

Type `help` to see all available commands, or try one of these:

• `products` — view your product catalogue
• `analytics` — see your business performance
• `inventory` — check stock levels
• `today` — today's snapshot
"""


def show() -> None:
    st.title("🤖 AI Assistant")
    st.caption("VyapaarMitra native business assistant")
    st.divider()

    _init_session()

    # --- Top toolbar: clear button ------------------------------------------
    col_title, col_clear = st.columns([8, 1])
    with col_clear:
        if st.button("🗑️ Clear", help="Clear conversation history"):
            st.session_state.chat_history = []
            st.session_state.chat_welcome_shown = False
            st.session_state.pending_op = None   # discard any pending write
            st.rerun()

    # --- Render welcome message on first load --------------------------------
    if not st.session_state.chat_welcome_shown:
        _add_message("assistant", WELCOME_MESSAGE)
        st.session_state.chat_welcome_shown = True

    # --- Render conversation history ----------------------------------------
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # --- Chat input ----------------------------------------------------------
    user_input = st.chat_input("Type a command (e.g. help, products, analytics)…")

    if user_input:
        # Echo user message
        _add_message("user", user_input)
        with st.chat_message("user"):
            st.markdown(user_input)

        # Clear sentinel
        if user_input.strip().lower() in ("clear", "cls", "reset"):
            st.session_state.chat_history = []
            st.session_state.chat_welcome_shown = False
            st.session_state.pending_op = None
            st.rerun()

        # Dispatch and show response
        with st.chat_message("assistant"):
            with st.spinner("Working…"):
                response, is_error = _dispatch(user_input)

        if response == "__clear__":
            st.session_state.chat_history = []
            st.session_state.chat_welcome_shown = False
            st.session_state.pending_op = None
            st.rerun()

        _add_message("assistant", response)
        with st.chat_message("assistant"):
            st.markdown(response)


# ---------------------------------------------------------------------------
# Standalone entry point
# ---------------------------------------------------------------------------
_imported_by_app = st.session_state.get("_ai_assistant_called_by_app", False)

if not _imported_by_app:
    try:
        st.set_page_config(
            page_title="AI Assistant — VyapaarMitra AI",
            page_icon="🤖",
            layout="wide",
        )
    except Exception:
        pass
    show()
