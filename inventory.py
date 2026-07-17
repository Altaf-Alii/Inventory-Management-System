"""
inventory.py
------------
Business logic for products and stock operations: adding products,
adjusting stock, deleting products, and searching - all with input
validation (no negative prices/stock allowed).
"""

from db_manager import DBManager, DatabaseError


class InventoryError(Exception):
    pass


def validate_price(price):
    try:
        price = float(price)
    except (ValueError, TypeError):
        raise InventoryError("Price must be a number.")
    if price < 0:
        raise InventoryError("Price cannot be negative.")
    return price


def validate_quantity(quantity):
    try:
        quantity = int(quantity)
    except (ValueError, TypeError):
        raise InventoryError("Quantity must be a whole number.")
    if quantity < 0:
        raise InventoryError("Quantity cannot be negative.")
    return quantity


def validate_name(name):
    if not name or not name.strip():
        raise InventoryError("Product name cannot be empty.")
    return name.strip()


class InventoryManager:
    def __init__(self, db: DBManager):
        self.db = db

    def add_product(self, name, category, price, quantity, supplier_name="",
                     supplier_contact="", low_stock_threshold=5):
        name = validate_name(name)
        price = validate_price(price)
        quantity = validate_quantity(quantity)
        threshold = validate_quantity(low_stock_threshold)

        product_id = self.db.add_product(
            name, category.strip() if category else "Uncategorized",
            price, quantity, supplier_name.strip() if supplier_name else "",
            supplier_contact.strip() if supplier_contact else "", threshold,
        )
        return self.db.get_product_by_id(product_id)

    def get_product(self, product_id):
        product = self.db.get_product_by_id(product_id)
        if not product:
            raise InventoryError(f"Product ID {product_id} not found.")
        return product

    def search(self, keyword):
        if not keyword or not keyword.strip():
            raise InventoryError("Search keyword cannot be empty.")
        return self.db.search_products(keyword.strip())

    def get_all(self):
        return self.db.get_all_products()

    def update_stock(self, product_id, new_quantity):
        """Set stock to an exact new value (used for restocking/corrections)."""
        self.get_product(product_id)  # raises if not found
        new_quantity = validate_quantity(new_quantity)
        try:
            self.db.update_product_field(product_id, "quantity", new_quantity)
        except DatabaseError as e:
            raise InventoryError(str(e))
        return self.db.get_product_by_id(product_id)

    def add_stock(self, product_id, amount):
        """Increase stock by `amount` (e.g. new shipment arrived)."""
        amount = validate_quantity(amount)
        if amount == 0:
            raise InventoryError("Amount to add must be greater than 0.")
        try:
            new_qty = self.db.adjust_quantity(product_id, amount)
        except DatabaseError as e:
            raise InventoryError(str(e))
        return new_qty

    def update_field(self, product_id, field, value):
        self.get_product(product_id)
        if field == "price":
            value = validate_price(value)
        elif field == "name":
            value = validate_name(value)
        try:
            self.db.update_product_field(product_id, field, value)
        except DatabaseError as e:
            raise InventoryError(str(e))

    def delete_product(self, product_id):
        self.get_product(product_id)  # raises if not found
        self.db.delete_product(product_id)

    def low_stock_products(self):
        products = self.db.get_all_products()
        return [p for p in products if p["quantity"] <= p["low_stock_threshold"]]
