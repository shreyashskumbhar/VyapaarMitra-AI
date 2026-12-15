
import sqlite3

DATABASE_NAME = "vyapaarmitra.db"


def get_connection():
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    conn = get_connection()
    cursor = conn.cursor()

    # Products table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            selling_price REAL NOT NULL CHECK(selling_price >= 0),
            cost_price REAL NOT NULL CHECK(cost_price >= 0),
            quantity INTEGER NOT NULL DEFAULT 0 CHECK(quantity >= 0),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Sales table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL CHECK(quantity > 0),
            selling_price REAL NOT NULL CHECK(selling_price >= 0),
            cost_price REAL NOT NULL CHECK(cost_price >= 0),
            total_revenue REAL NOT NULL,
            total_cost REAL NOT NULL,
            sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
    """)

    # Expenses table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT NOT NULL,
            amount REAL NOT NULL CHECK(amount >= 0),
            expense_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


def seed_demo_data():
    """
    Insert demo data only when the database is empty (e.g. fresh Streamlit Cloud deploy).
    Safe to call every startup — does nothing if products already exist.

    All inserts (products, sales, stock updates, expenses) are performed in a
    single atomic transaction: either everything commits or everything rolls back.
    Product IDs are resolved by name after insertion so the mapping is always
    correct regardless of the AUTOINCREMENT sequence value.
    """
    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Guard — skip entirely if any products already exist
        cursor.execute("SELECT COUNT(*) FROM products")
        if cursor.fetchone()[0] > 0:
            return

        # --- Demo products (name, selling_price, cost_price, initial_quantity) ---
        demo_products = [
            ("Masala Chai",        10.0,  4.0,  50),
            ("Samosa (2 pcs)",     20.0,  8.0,  40),
            ("Bread Pakora",       15.0,  6.0,  30),
            ("Cold Drink (250ml)", 25.0, 12.0,  25),
            ("Vada Pav",           18.0,  7.0,  35),
        ]
        cursor.executemany(
            "INSERT INTO products (name, selling_price, cost_price, quantity) VALUES (?, ?, ?, ?)",
            demo_products,
        )
        # No commit here — products stay in the same transaction as sales/expenses

        # Resolve exact IDs by name — safe regardless of AUTOINCREMENT sequence
        product_names = [row[0] for row in demo_products]
        placeholders = ",".join("?" * len(product_names))
        cursor.execute(
            f"SELECT id, name, selling_price, cost_price FROM products WHERE name IN ({placeholders})",
            product_names,
        )
        p = {
            row["name"]: {"id": row["id"], "sp": row["selling_price"], "cp": row["cost_price"]}
            for row in cursor.fetchall()
        }

        # Convenience aliases for readability
        chai   = p["Masala Chai"]
        samosa = p["Samosa (2 pcs)"]
        pakora = p["Bread Pakora"]
        drink  = p["Cold Drink (250ml)"]
        vada   = p["Vada Pav"]

        # --- Demo sales (product_id, qty, selling_price, cost_price,
        #                  total_revenue, total_cost, sale_date) ---
        demo_sales = [
            (chai["id"],   5, chai["sp"],   chai["cp"],   5 * chai["sp"],   5 * chai["cp"],   "2026-12-10 09:00:00"),
            (samosa["id"], 3, samosa["sp"], samosa["cp"], 3 * samosa["sp"], 3 * samosa["cp"], "2026-12-10 10:30:00"),
            (pakora["id"], 4, pakora["sp"], pakora["cp"], 4 * pakora["sp"], 4 * pakora["cp"], "2026-12-11 08:45:00"),
            (drink["id"],  2, drink["sp"],  drink["cp"],  2 * drink["sp"],  2 * drink["cp"],  "2026-12-11 12:00:00"),
            (vada["id"],   6, vada["sp"],   vada["cp"],   6 * vada["sp"],   6 * vada["cp"],   "2026-12-12 09:15:00"),
            (chai["id"],   8, chai["sp"],   chai["cp"],   8 * chai["sp"],   8 * chai["cp"],   "2026-12-12 11:00:00"),
            (samosa["id"], 5, samosa["sp"], samosa["cp"], 5 * samosa["sp"], 5 * samosa["cp"], "2026-12-13 10:00:00"),
            (pakora["id"], 3, pakora["sp"], pakora["cp"], 3 * pakora["sp"], 3 * pakora["cp"], "2026-12-13 14:30:00"),
            (vada["id"],   4, vada["sp"],   vada["cp"],   4 * vada["sp"],   4 * vada["cp"],   "2026-12-14 09:30:00"),
            (drink["id"],  3, drink["sp"],  drink["cp"],  3 * drink["sp"],  3 * drink["cp"],  "2026-12-14 16:00:00"),
        ]
        cursor.executemany(
            """INSERT INTO sales
               (product_id, quantity, selling_price, cost_price, total_revenue, total_cost, sale_date)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            demo_sales,
        )

        # Deduct sold quantities from each product's stock
        sales_qty: dict = {}
        for sale in demo_sales:
            pid, qty = sale[0], sale[1]
            sales_qty[pid] = sales_qty.get(pid, 0) + qty
        for pid, qty in sales_qty.items():
            cursor.execute(
                "UPDATE products SET quantity = MAX(0, quantity - ?) WHERE id = ?",
                (qty, pid),
            )

        # --- Demo expenses (description, amount, expense_date) ---
        demo_expenses = [
            ("Raw material purchase",  350.0, "2026-12-10 08:00:00"),
            ("Cart rental",            150.0, "2026-12-11 08:00:00"),
            ("Gas cylinder refill",    200.0, "2026-12-12 08:00:00"),
            ("Packaging material",      80.0, "2026-12-13 08:00:00"),
            ("Transportation charges",  60.0, "2026-12-14 08:00:00"),
        ]
        cursor.executemany(
            "INSERT INTO expenses (description, amount, expense_date) VALUES (?, ?, ?)",
            demo_expenses,
        )

        # Single commit — all inserts (products, sales, stock updates, expenses)
        # land atomically. Nothing is persisted until this point.
        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    initialize_database()
    print("VyapaarMitra AI database initialized successfully!")
