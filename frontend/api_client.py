"""
api_client.py — VyapaarMitra-AI Frontend API Client

Single source of truth for all HTTP communication with the FastAPI backend.
Every function in this module:
  - Builds the full URL from config.API_BASE_URL.
  - Attaches config.HEADERS (which carries the X-API-Key) to protected calls.
  - Applies a consistent timeout via config.REQUEST_TIMEOUT.
  - Returns a plain Python dict or list on success.
  - Returns a dict with an "error" key on any failure — pages never crash,
    they receive a structured error they can display with st.error().

No business logic lives here. No validation is duplicated from the backend.
"""

import requests

from config import API_BASE_URL, HEADERS, REQUEST_TIMEOUT


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _get(path: str, *, auth: bool = True) -> dict | list:
    """
    Issue a GET request to the backend.

    Args:
        path:  URL path, e.g. "/products". Must start with "/".
        auth:  Whether to attach the X-API-Key header. Default True.

    Returns:
        Parsed JSON as dict or list, or {"error": "<message>"} on failure.
    """
    url = f"{API_BASE_URL}{path}"
    headers = HEADERS if auth else {}

    try:
        response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
        return _handle_response(response)

    except requests.exceptions.ConnectionError:
        return {"error": "Cannot reach the backend. Is the FastAPI server running?"}

    except requests.exceptions.Timeout:
        return {"error": f"Request timed out after {REQUEST_TIMEOUT} seconds."}

    except Exception as e:
        return {"error": f"Unexpected error: {e}"}


def _post(path: str, payload: dict) -> dict:
    """
    Issue a POST request with a JSON body to a protected endpoint.

    Args:
        path:    URL path, e.g. "/products".
        payload: Dict that will be serialised as JSON.

    Returns:
        Parsed JSON as dict, or {"error": "<message>"} on failure.
    """
    url = f"{API_BASE_URL}{path}"

    try:
        response = requests.post(
            url,
            json=payload,
            headers=HEADERS,
            timeout=REQUEST_TIMEOUT,
        )
        return _handle_response(response)

    except requests.exceptions.ConnectionError:
        return {"error": "Cannot reach the backend. Is the FastAPI server running?"}

    except requests.exceptions.Timeout:
        return {"error": f"Request timed out after {REQUEST_TIMEOUT} seconds."}

    except Exception as e:
        return {"error": f"Unexpected error: {e}"}


def _put(path: str, payload: dict) -> dict:
    """
    Issue a PUT request with a JSON body to a protected endpoint.

    Args:
        path:    URL path, e.g. "/products/3".
        payload: Dict of fields to update. Must never contain null values
                 (the backend returns 400 for explicit nulls).

    Returns:
        Parsed JSON as dict, or {"error": "<message>"} on failure.
    """
    url = f"{API_BASE_URL}{path}"

    try:
        response = requests.put(
            url,
            json=payload,
            headers=HEADERS,
            timeout=REQUEST_TIMEOUT,
        )
        return _handle_response(response)

    except requests.exceptions.ConnectionError:
        return {"error": "Cannot reach the backend. Is the FastAPI server running?"}

    except requests.exceptions.Timeout:
        return {"error": f"Request timed out after {REQUEST_TIMEOUT} seconds."}

    except Exception as e:
        return {"error": f"Unexpected error: {e}"}


def _handle_response(response: requests.Response) -> dict | list:
    """
    Translate an HTTP response into a Python object or a structured error dict.

    Rules:
      - 2xx with a JSON body  → return the parsed JSON (dict or list).
      - 2xx with empty body   → return {"message": "Success"}.
      - 4xx / 5xx             → return {"error": "<status>: <detail from backend>"}.
      - Non-JSON body         → return {"error": "Non-JSON response from server"}.
    """
    # --- successful response -------------------------------------------------
    if response.ok:
        if not response.content:
            return {"message": "Success"}
        try:
            return response.json()
        except ValueError:
            return {"error": "Non-JSON response from server."}

    # --- error response — try to extract FastAPI's "detail" field ------------
    try:
        body = response.json()
        detail = body.get("detail", response.text)
    except ValueError:
        detail = response.text or "No detail provided."

    return {"error": f"HTTP {response.status_code}: {detail}"}


# ---------------------------------------------------------------------------
# Public API — one function per business operation
# ---------------------------------------------------------------------------

def get_products() -> list | dict:
    """
    Fetch the full product catalogue from the backend.

    Calls: GET /products  (authenticated)

    Returns:
        List of product dicts, each containing:
            id, name, selling_price, cost_price, quantity, created_at
        Or {"error": "..."} on failure.
    """
    return _get("/products")


def add_product(data: dict) -> dict:
    """
    Add a new product to the catalogue.

    Calls: POST /products  (authenticated, expects 201)

    Args:
        data: Must contain all four required fields:
              {
                "name":          str  (1–100 chars, unique),
                "selling_price": float (>= 0),
                "cost_price":    float (>= 0),
                "quantity":      int  (>= 0)
              }

    Returns:
        {"message": "...", "product_id": int, "name": str}
        Or {"error": "..."} on failure (400 duplicate, 422 validation, etc.).
    """
    return _post("/products", data)


def update_product(product_id: int, data: dict) -> dict:
    """
    Update one or more fields of an existing product.

    Calls: PUT /products/{product_id}  (authenticated)

    Args:
        product_id: Integer ID of the product to update (must exist).
        data:       Dict containing ONLY the fields to update — omit any
                    field you are not changing. Never pass None/null values.
                    Allowed keys: "selling_price", "cost_price", "quantity".

    Returns:
        {"message": "...", "product_id": int, "updated_fields": dict}
        Or {"error": "..."} on failure (400, 404, 422, etc.).
    """
    return _put(f"/products/{product_id}", data)


def get_sales() -> list | dict:
    """
    Fetch the full sales history, most recent first.

    Calls: GET /sales  (authenticated)

    Returns:
        List of sale dicts, each containing:
            id, product_name, quantity, selling_price, cost_price,
            total_revenue, total_cost, gross_profit, sale_date
        Or {"error": "..."} on failure.
    """
    return _get("/sales")


def record_sale(data: dict) -> dict:
    """
    Record a new sale transaction.

    Calls: POST /sales  (authenticated, expects 201)

    Side effect: the backend automatically deducts the sold quantity from
    the product's stock in the same atomic transaction.

    Args:
        data: {
                "product_id": int  (> 0, must reference an existing product),
                "quantity":   int  (> 0, must not exceed current stock)
              }

    Returns:
        {
          "message": "...", "sale_id": int, "product": str,
          "quantity_sold": int, "total_revenue": float,
          "total_cost": float, "gross_profit": float, "remaining_stock": int
        }
        Or {"error": "..."} on failure (400 insufficient stock, 404 not found,
        422 validation, etc.).
    """
    return _post("/sales", data)


def get_expenses() -> list | dict:
    """
    Fetch the full expense history, most recent first.

    Calls: GET /expenses  (authenticated)

    Returns:
        List of expense dicts, each containing:
            id, description, amount, expense_date
        Or {"error": "..."} on failure.
    """
    return _get("/expenses")


def add_expense(data: dict) -> dict:
    """
    Log a new business expense.

    Calls: POST /expenses  (authenticated, expects 201)

    Args:
        data: {
                "description": str   (1–200 chars),
                "amount":      float (strictly > 0, not >= 0)
              }

    Returns:
        {"message": "...", "expense_id": int, "description": str, "amount": float}
        Or {"error": "..."} on failure (400, 422, etc.).
    """
    return _post("/expenses", data)


def get_inventory() -> list | dict:
    """
    Fetch the full inventory with computed stock values and status labels.

    Calls: GET /inventory  (authenticated)

    Returns:
        List of inventory dicts ordered alphabetically by name, each containing:
            id, name, quantity, selling_price, cost_price,
            stock_value  (quantity × cost_price, computed by backend),
            stock_status ("In Stock" | "Low Stock" | "Out of Stock")
        Or {"error": "..."} on failure.
    """
    return _get("/inventory")


def get_analytics() -> dict:
    """
    Fetch aggregated business analytics for all-time and today.

    Calls: GET /analytics  (authenticated)

    Returns:
        {
          "overall": {
            "revenue": float, "cost": float, "gross_profit": float,
            "units_sold": int, "total_transactions": int,
            "total_expenses": float, "net_profit": float,
            "inventory_units": int
          },
          "today": {
            "revenue": float, "cost": float, "gross_profit": float,
            "units_sold": int, "total_transactions": int,
            "total_expenses": float, "net_profit": float
          }
        }
        All numeric fields default to 0 when no data exists.
        "today" is scoped to the server's local date.
        Or {"error": "..."} on failure.
    """
    return _get("/analytics")


# ---------------------------------------------------------------------------
# Health check — public, no API key needed
# ---------------------------------------------------------------------------

def check_health() -> dict:
    """
    Ping the backend health endpoint. Used by the sidebar status indicator.

    Calls: GET /health  (no authentication)

    Returns:
        {"status": "healthy"} on success, or {"error": "..."} on failure.
    """
    return _get("/health", auth=False)


# ---------------------------------------------------------------------------
# JWT token for IBM watsonx Orchestrate embedded chat
# ---------------------------------------------------------------------------

def get_jwt_token() -> dict:
    """
    Request a fresh RS256 JWT from the backend for the wxoLoader embed widget.

    Calls: POST /auth/token  (authenticated — X-API-Key sent server-side)

    The API key is attached by _post() via config.HEADERS and never reaches
    the browser. Only the returned token string is passed to the frontend HTML.

    Returns:
        {"token": "<RS256 JWT>", "expires_in": 600}
        Or {"error": "..."} on failure.
    """
    return _post("/auth/token", {})
