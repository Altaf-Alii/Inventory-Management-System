"""
sales.py
--------
Handles sales transactions: validates a sale, reduces inventory
automatically, and records it in the sales history.
"""

from db_manager import DBManager, DatabaseError
from inventory import InventoryManager, InventoryError, validate_quantity


class SalesError(Exception):
    pass


class SalesManager:
    def __init__(self, db: DBManager, inventory: InventoryManager):
        self.db = db
        self.inventory = inventory

    def sell_product(self, product_id, quantity_sold):
        product = self.inventory.get_product(product_id)  # raises if not found
        quantity_sold = validate_quantity(quantity_sold)

        if quantity_sold == 0:
            raise SalesError("Quantity sold must be greater than 0.")
        if quantity_sold > product["quantity"]:
            raise SalesError(
                f"Cannot sell {quantity_sold} unit(s) - only {product['quantity']} "
                f"in stock for '{product['name']}'."
            )

        total_amount = round(quantity_sold * product["price"], 2)

        try:
            self.db.adjust_quantity(product_id, -quantity_sold)
        except DatabaseError as e:
            raise SalesError(str(e))

        self.db.record_sale(
            product_id, product["name"], quantity_sold, product["price"], total_amount
        )

        return {
            "product_name": product["name"],
            "quantity_sold": quantity_sold,
            "unit_price": product["price"],
            "total_amount": total_amount,
        }

    def get_all_sales(self):
        return self.db.get_all_sales()
