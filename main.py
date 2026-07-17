"""
main.py
-------
Entry point of the Inventory Management System.
Menu:
1. Add Product
2. Update Stock
3. Sell Product
4. View Inventory
5. Generate Reports
6. Search Product
7. Delete Product
8. Exit
"""

from db_manager import DBManager
from inventory import InventoryManager, InventoryError
from sales import SalesManager, SalesError
from reports import ReportManager


def print_header(title: str):
    print("\n" + "=" * 48)
    print(title.center(48))
    print("=" * 48)


def display_product(p: dict):
    print(f"[{p['product_id']}] {p['name']} | {p['category']} | "
          f"${p['price']:.2f} | Qty: {p['quantity']} | "
          f"Supplier: {p['supplier_name'] or '-'}")


def add_product_flow(inventory: InventoryManager):
    print_header("Add New Product")
    name = input("Product name: ").strip()
    category = input("Category: ").strip()
    price = input("Price: ").strip()
    quantity = input("Initial quantity: ").strip()
    supplier_name = input("Supplier name (optional): ").strip()
    supplier_contact = input("Supplier contact (optional): ").strip()
    threshold = input("Low stock threshold (default 5): ").strip() or "5"

    try:
        product = inventory.add_product(
            name, category, price, quantity, supplier_name, supplier_contact, threshold
        )
        print(f"\nProduct added successfully with ID {product['product_id']}.")
    except InventoryError as e:
        print(f"Error: {e}")


def update_stock_flow(inventory: InventoryManager):
    print_header("Update Stock")
    product_id = input("Product ID: ").strip()
    if not product_id.isdigit():
        print("Invalid product ID.")
        return

    try:
        product = inventory.get_product(int(product_id))
    except InventoryError as e:
        print(f"Error: {e}")
        return

    display_product(product)
    print("1. Add stock (new shipment arrived)")
    print("2. Set exact quantity (correction)")
    choice = input("Choose option (1-2): ").strip()

    try:
        if choice == "1":
            amount = input("Amount to add: ").strip()
            new_qty = inventory.add_stock(int(product_id), amount)
            print(f"Stock updated. New quantity: {new_qty}")
        elif choice == "2":
            new_qty = input("New exact quantity: ").strip()
            updated = inventory.update_stock(int(product_id), new_qty)
            print(f"Stock updated. New quantity: {updated['quantity']}")
        else:
            print("Invalid option.")
    except InventoryError as e:
        print(f"Error: {e}")


def sell_product_flow(sales: SalesManager):
    print_header("Sell Product")
    product_id = input("Product ID: ").strip()
    if not product_id.isdigit():
        print("Invalid product ID.")
        return

    quantity = input("Quantity sold: ").strip()

    try:
        result = sales.sell_product(int(product_id), quantity)
        print(f"\nSale recorded: {result['quantity_sold']} x {result['product_name']} "
              f"@ ${result['unit_price']:.2f} = ${result['total_amount']:.2f}")
    except (SalesError, InventoryError) as e:
        print(f"Error: {e}")


def view_inventory_flow(inventory: InventoryManager):
    products = inventory.get_all()
    if not products:
        print("\nNo products in inventory yet.")
        return

    print_header(f"Inventory ({len(products)} products)")
    for p in products:
        display_product(p)


def search_product_flow(inventory: InventoryManager):
    keyword = input("Search by name or category: ").strip()
    try:
        results = inventory.search(keyword)
    except InventoryError as e:
        print(f"Error: {e}")
        return

    if not results:
        print(f"No products found matching '{keyword}'.")
        return

    print_header(f"Search Results ({len(results)})")
    for p in results:
        display_product(p)


def delete_product_flow(inventory: InventoryManager):
    product_id = input("Product ID to delete: ").strip()
    if not product_id.isdigit():
        print("Invalid product ID.")
        return

    try:
        product = inventory.get_product(int(product_id))
    except InventoryError as e:
        print(f"Error: {e}")
        return

    display_product(product)
    confirm = input("Delete this product? (yes/no): ").strip().lower()
    if confirm == "yes":
        inventory.delete_product(int(product_id))
        print("Product deleted.")
    else:
        print("Cancelled.")


def reports_flow(reports: ReportManager):
    print_header("Generate Reports")
    print("1. Full report (saved to file)")
    print("2. Total inventory value")
    print("3. Best-selling products")
    print("4. Low stock alerts")
    print("5. Sales summary")
    print("6. Best-sellers chart (graph)")
    choice = input("Choose option (1-6): ").strip()

    if choice == "1":
        path, text = reports.generate_full_report()
        print(f"\nReport saved to: {path}\n")
        print(text)
    elif choice == "2":
        value = reports.total_inventory_value()
        print(f"Total inventory value: ${value:,.2f}")
    elif choice == "3":
        best = reports.best_selling_products()
        if not best:
            print("No sales recorded yet.")
        for i, (name, qty) in enumerate(best, 1):
            print(f"{i}. {name} - {qty} unit(s) sold")
    elif choice == "4":
        low = reports.low_stock_alerts()
        if not low:
            print("No products are low on stock.")
        for p in low:
            print(f"[ALERT] {p['name']} - {p['quantity']} left (threshold: {p['low_stock_threshold']})")
    elif choice == "5":
        summary = reports.sales_summary()
        print(f"Total transactions: {summary['total_transactions']}")
        print(f"Total units sold: {summary['total_units_sold']}")
        print(f"Total revenue: ${summary['total_revenue']:,.2f}")
    elif choice == "6":
        reports.plot_best_sellers()
    else:
        print("Invalid option.")


def main():
    db = DBManager()
    inventory = InventoryManager(db)
    sales = SalesManager(db, inventory)
    reports = ReportManager(db, inventory)

    while True:
        print_header("Inventory Management System")
        print("1. Add Product")
        print("2. Update Stock")
        print("3. Sell Product")
        print("4. View Inventory")
        print("5. Generate Reports")
        print("6. Search Product")
        print("7. Delete Product")
        print("8. Exit")
        choice = input("Select an option (1-8): ").strip()

        if choice == "1":
            add_product_flow(inventory)
        elif choice == "2":
            update_stock_flow(inventory)
        elif choice == "3":
            sell_product_flow(sales)
        elif choice == "4":
            view_inventory_flow(inventory)
        elif choice == "5":
            reports_flow(reports)
        elif choice == "6":
            search_product_flow(inventory)
        elif choice == "7":
            delete_product_flow(inventory)
        elif choice == "8":
            print("\nGoodbye!")
            break
        else:
            print("Invalid choice. Please select 1-8.")


if __name__ == "__main__":
    main()
