from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field
from typing import Optional
import os

from database import get_connection, initialize_database, seed_demo_data


# --------------------------------------------------
# 1. FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="VyapaarMitra AI API",
    description="Business management API for street vendors",
    version="1.0.0"
)

# --------------------------------------------------
# API AUTHENTICATION
# --------------------------------------------------

API_KEY = os.getenv("VYAPAARMITRA_API_KEY")

api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False
)


def verify_api_key(api_key: str = Depends(api_key_header)):
    if not API_KEY or api_key != API_KEY:
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing API key"
        )
    return api_key


@app.on_event("startup")
def startup():
    initialize_database()
    seed_demo_data()


# --------------------------------------------------
# JWT AUTH ROUTER
# Imported after verify_api_key is defined above so
# auth.py can reference it without a circular import.
# --------------------------------------------------

from auth import router as auth_router  # noqa: E402
app.include_router(auth_router)


# --------------------------------------------------
# 2. PRODUCT MODELS
# --------------------------------------------------

class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    selling_price: float = Field(ge=0)
    cost_price: float = Field(ge=0)
    quantity: int = Field(ge=0)


class ProductUpdate(BaseModel):
    selling_price: Optional[float] = Field(default=None, ge=0)
    cost_price: Optional[float] = Field(default=None, ge=0)
    quantity: Optional[int] = Field(default=None, ge=0)


# --------------------------------------------------
# 3. SALES MODEL
# --------------------------------------------------

class SaleCreate(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)



# --------------------------------------------------
# 4. EXPENSE MODEL
# --------------------------------------------------

class ExpenseCreate(BaseModel):
    description: str = Field(min_length=1, max_length=200)
    amount: float = Field(gt=0)



# --------------------------------------------------
# 4. HOME AND HEALTH ENDPOINTS
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "Welcome to VyapaarMitra AI API!",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


# --------------------------------------------------
# 5. ADD PRODUCT
# --------------------------------------------------

@app.post("/products", status_code=201, dependencies=[Depends(verify_api_key)])
def add_product(product: ProductCreate):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        name = product.name.strip()

        if not name:
            raise HTTPException(
                status_code=400,
                detail="Product name cannot be empty"
            )

        cursor.execute(
            """
            INSERT INTO products
            (name, selling_price, cost_price, quantity)
            VALUES (?, ?, ?, ?)
            """,
            (
                name,
                product.selling_price,
                product.cost_price,
                product.quantity
            )
        )

        conn.commit()

        return {
            "message": "Product added successfully",
            "product_id": cursor.lastrowid,
            "name": name
        }

    except HTTPException:
        conn.rollback()
        raise

    except Exception as e:
        conn.rollback()

        if "UNIQUE constraint failed" in str(e):
            raise HTTPException(
                status_code=409,
                detail="Product already exists"
            )

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        conn.close()


# --------------------------------------------------
# 6. VIEW ALL PRODUCTS
# --------------------------------------------------

@app.get("/products", dependencies=[Depends(verify_api_key)])
def view_products():

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT * FROM products")
        products = cursor.fetchall()

        return [dict(product) for product in products]

    finally:
        conn.close()


# --------------------------------------------------
# 7. UPDATE PRODUCT
# --------------------------------------------------

@app.put("/products/{product_id}", dependencies=[Depends(verify_api_key)])
def update_product(
    product_id: int,
    product: ProductUpdate
):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        update_data = product.model_dump(exclude_unset=True)

        if not update_data or any(
            value is None for value in update_data.values()
        ):
            raise HTTPException(
                status_code=400,
                detail="Provide valid fields to update"
            )

        cursor.execute(
            "SELECT id FROM products WHERE id = ?",
            (product_id,)
        )

        existing_product = cursor.fetchone()

        if existing_product is None:
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )

        allowed_fields = [
            "selling_price",
            "cost_price",
            "quantity"
        ]

        fields = [
            field for field in allowed_fields
            if field in update_data
        ]

        set_clause = ", ".join(
            f"{field} = ?" for field in fields
        )

        values = [update_data[field] for field in fields]
        values.append(product_id)

        cursor.execute(
            f"UPDATE products SET {set_clause} WHERE id = ?",
            values
        )

        conn.commit()

        return {
            "message": "Product updated successfully",
            "product_id": product_id,
            "updated_fields": update_data
        }

    except HTTPException:
        conn.rollback()
        raise

    except Exception as e:
        conn.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        conn.close()


# --------------------------------------------------
# 8. RECORD SALE
# --------------------------------------------------

@app.post("/sales", status_code=201, dependencies=[Depends(verify_api_key)])
def record_sale(sale: SaleCreate):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Check whether the product exists
        cursor.execute(
            "SELECT * FROM products WHERE id = ?",
            (sale.product_id,)
        )

        product = cursor.fetchone()

        if product is None:
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )

        # Check available stock
        if product["quantity"] < sale.quantity:
            raise HTTPException(
                status_code=400,
                detail="Insufficient stock"
            )

        # Calculate revenue and cost
        total_revenue = (
            product["selling_price"] * sale.quantity
        )

        total_cost = (
            product["cost_price"] * sale.quantity
        )

        # Insert sale into database
        cursor.execute(
            """
            INSERT INTO sales
            (
                product_id,
                quantity,
                selling_price,
                cost_price,
                total_revenue,
                total_cost
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                sale.product_id,
                sale.quantity,
                product["selling_price"],
                product["cost_price"],
                total_revenue,
                total_cost
            )
        )

        sale_id = cursor.lastrowid

        # Automatically reduce inventory
        cursor.execute(
            """
            UPDATE products
            SET quantity = quantity - ?
            WHERE id = ?
            """,
            (
                sale.quantity,
                sale.product_id
            )
        )

        conn.commit()

        # Return sale confirmation
        return {
            "message": "Sale recorded successfully",
            "sale_id": sale_id,
            "product": product["name"],
            "quantity_sold": sale.quantity,
            "total_revenue": total_revenue,
            "total_cost": total_cost,
            "gross_profit": total_revenue - total_cost,
            "remaining_stock": (
                product["quantity"] - sale.quantity
            )
        }

    except HTTPException:
        conn.rollback()
        raise

    except Exception as e:
        conn.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        conn.close()


# --------------------------------------------------
# 9. VIEW SALES HISTORY
# --------------------------------------------------

@app.get("/sales", dependencies=[Depends(verify_api_key)])
def view_sales():

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT
                sales.id,
                products.name AS product_name,
                sales.quantity,
                sales.selling_price,
                sales.cost_price,
                sales.total_revenue,
                sales.total_cost,
                (sales.total_revenue - sales.total_cost)
                    AS gross_profit,
                sales.sale_date
            FROM sales
            JOIN products
                ON sales.product_id = products.id
            ORDER BY sales.sale_date DESC
        """)

        sales = cursor.fetchall()

        return [dict(sale) for sale in sales]

    finally:
        conn.close()



# --------------------------------------------------
# 10. ADD BUSINESS EXPENSE
# --------------------------------------------------

@app.post("/expenses", status_code=201, dependencies=[Depends(verify_api_key)])
def add_expense(expense: ExpenseCreate):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        description = expense.description.strip()

        if not description:
            raise HTTPException(
                status_code=400,
                detail="Expense description cannot be empty"
            )

        cursor.execute(
            """
            INSERT INTO expenses (description, amount)
            VALUES (?, ?)
            """,
            (description, expense.amount)
        )

        conn.commit()

        return {
            "message": "Expense recorded successfully",
            "expense_id": cursor.lastrowid,
            "description": description,
            "amount": expense.amount
        }

    except HTTPException:
        conn.rollback()
        raise

    except Exception as e:
        conn.rollback()
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        conn.close()



# --------------------------------------------------
# 11. VIEW EXPENSE HISTORY
# --------------------------------------------------

@app.get("/expenses", dependencies=[Depends(verify_api_key)])
def view_expenses():

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT *
            FROM expenses
            ORDER BY expense_date DESC
        """)

        expenses = cursor.fetchall()

        return [dict(expense) for expense in expenses]

    finally:
        conn.close() 



# --------------------------------------------------
# 12. INVENTORY MANAGEMENT
# --------------------------------------------------

@app.get("/inventory", dependencies=[Depends(verify_api_key)])
def view_inventory():

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT
                id,
                name,
                quantity,
                selling_price,
                cost_price,
                (quantity * cost_price) AS stock_value
            FROM products
            ORDER BY name
        """)

        products = cursor.fetchall()

        inventory = []

        for product in products:

            if product["quantity"] == 0:
                status = "Out of Stock"

            elif product["quantity"] <= 10:
                status = "Low Stock"

            else:
                status = "In Stock"

            item = dict(product)
            item["stock_status"] = status

            inventory.append(item)

        return inventory

    finally:
        conn.close()



# --------------------------------------------------
# 13. BUSINESS ANALYTICS
# --------------------------------------------------

@app.get("/analytics", dependencies=[Depends(verify_api_key)])
def business_analytics():

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Overall sales performance
        cursor.execute("""
            SELECT
                COALESCE(SUM(total_revenue), 0) AS revenue,
                COALESCE(SUM(total_cost), 0) AS cost,
                COALESCE(SUM(total_revenue - total_cost), 0) AS gross_profit,
                COALESCE(SUM(quantity), 0) AS units_sold,
                COUNT(*) AS total_transactions
            FROM sales
        """)

        overall_sales = dict(cursor.fetchone())

        # Overall expenses
        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0) AS expenses
            FROM expenses
        """)

        overall_expenses = cursor.fetchone()["expenses"]

        # Overall inventory
        cursor.execute("""
            SELECT COALESCE(SUM(quantity), 0) AS inventory_units
            FROM products
        """)

        inventory_units = cursor.fetchone()["inventory_units"]

        overall_net_profit = (
            overall_sales["gross_profit"] - overall_expenses
        )

        # Today's sales performance
        cursor.execute("""
            SELECT
                COALESCE(SUM(total_revenue), 0) AS revenue,
                COALESCE(SUM(total_cost), 0) AS cost,
                COALESCE(SUM(total_revenue - total_cost), 0) AS gross_profit,
                COALESCE(SUM(quantity), 0) AS units_sold,
                COUNT(*) AS total_transactions
            FROM sales
            WHERE DATE(sale_date) = DATE('now', 'localtime')
        """)

        today_sales = dict(cursor.fetchone())

        # Today's expenses
        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0) AS expenses
            FROM expenses
            WHERE DATE(expense_date) = DATE('now', 'localtime')
        """)

        today_expenses = cursor.fetchone()["expenses"]

        today_net_profit = (
            today_sales["gross_profit"] - today_expenses
        )

        return {
            "overall": {
                **overall_sales,
                "total_expenses": overall_expenses,
                "net_profit": overall_net_profit,
                "inventory_units": inventory_units
            },
            "today": {
                **today_sales,
                "total_expenses": today_expenses,
                "net_profit": today_net_profit
            }
        }

    finally:
        conn.close()




