"""
db_manager.py
-------------
Handles ALL database interaction (SQLite). Every other module talks to
the database only through this file. All queries use parameterized
placeholders ("?") to prevent SQL injection.
"""

import sqlite3
import os
from datetime import datetime


class DatabaseError(Exception):
    pass


class DBManager:
    def __init__(self, db_path="data/inventory.db"):
        folder = os.path.dirname(db_path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        self.db_path = db_path
        self._init_db()

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        conn = self._get_connection()
        try:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    category TEXT,
                    price REAL NOT NULL,
                    quantity INTEGER NOT NULL DEFAULT 0,
                    supplier_name TEXT,
                    supplier_contact TEXT,
                    low_stock_threshold INTEGER NOT NULL DEFAULT 5,
                    created_at TEXT NOT NULL
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS sales (
                    sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id INTEGER NOT NULL,
                    product_name TEXT NOT NULL,
                    quantity_sold INTEGER NOT NULL,
                    unit_price REAL NOT NULL,
                    total_amount REAL NOT NULL,
                    timestamp TEXT NOT NULL,
                    FOREIGN KEY (product_id) REFERENCES products (product_id)
                )
            """)
            conn.commit()
        finally:
            conn.close()

    # ---------- PRODUCT CRUD ----------
    def add_product(self, name, category, price, quantity, supplier_name,
                     supplier_contact, low_stock_threshold):
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                """INSERT INTO products
                   (name, category, price, quantity, supplier_name,
                    supplier_contact, low_stock_threshold, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (name, category, price, quantity, supplier_name,
                 supplier_contact, low_stock_threshold,
                 datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            )
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()

    def get_product_by_id(self, product_id):
        conn = self._get_connection()
        try:
            row = conn.execute(
                "SELECT * FROM products WHERE product_id = ?", (product_id,)
            ).fetchone()
            return dict(row) if row else None
        finally:
            conn.close()

    def search_products(self, keyword):
        """Case-insensitive search by name or category."""
        conn = self._get_connection()
        try:
            pattern = f"%{keyword.lower()}%"
            rows = conn.execute(
                """SELECT * FROM products
                   WHERE LOWER(name) LIKE ? OR LOWER(category) LIKE ?
                   ORDER BY name""",
                (pattern, pattern),
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def get_all_products(self):
        conn = self._get_connection()
        try:
            rows = conn.execute("SELECT * FROM products ORDER BY product_id").fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def update_product_field(self, product_id, field, value):
        allowed_fields = {"name", "category", "price", "quantity",
                          "supplier_name", "supplier_contact", "low_stock_threshold"}
        if field not in allowed_fields:
            raise DatabaseError(f"Invalid field for update: {field}")

        conn = self._get_connection()
        try:
            conn.execute(
                f"UPDATE products SET {field} = ? WHERE product_id = ?",
                (value, product_id),
            )
            conn.commit()
        finally:
            conn.close()

    def adjust_quantity(self, product_id, delta):
        """Add (positive) or remove (negative) stock atomically."""
        conn = self._get_connection()
        try:
            row = conn.execute(
                "SELECT quantity FROM products WHERE product_id = ?", (product_id,)
            ).fetchone()
            if not row:
                raise DatabaseError(f"Product ID {product_id} not found.")

            new_quantity = row["quantity"] + delta
            if new_quantity < 0:
                raise DatabaseError(
                    f"Cannot reduce stock below 0 (current: {row['quantity']}, "
                    f"requested change: {delta})."
                )

            conn.execute(
                "UPDATE products SET quantity = ? WHERE product_id = ?",
                (new_quantity, product_id),
            )
            conn.commit()
            return new_quantity
        finally:
            conn.close()

    def delete_product(self, product_id):
        conn = self._get_connection()
        try:
            conn.execute("DELETE FROM products WHERE product_id = ?", (product_id,))
            conn.commit()
        finally:
            conn.close()

    # ---------- SALES ----------
    def record_sale(self, product_id, product_name, quantity_sold, unit_price, total_amount):
        conn = self._get_connection()
        try:
            conn.execute(
                """INSERT INTO sales
                   (product_id, product_name, quantity_sold, unit_price,
                    total_amount, timestamp)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (product_id, product_name, quantity_sold, unit_price, total_amount,
                 datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            )
            conn.commit()
        finally:
            conn.close()

    def get_all_sales(self):
        conn = self._get_connection()
        try:
            rows = conn.execute("SELECT * FROM sales ORDER BY sale_id").fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()
