"""
reports.py
----------
Generates inventory and sales reports: total inventory value,
best-selling products, low stock alerts, and a full sales summary.
Reports are saved as timestamped .txt files. Bonus: sales trend
graphs via matplotlib.
"""

import os
from collections import defaultdict
from datetime import datetime

from db_manager import DBManager
from inventory import InventoryManager


class ReportManager:
    def __init__(self, db: DBManager, inventory: InventoryManager, reports_dir="data/reports"):
        self.db = db
        self.inventory = inventory
        self.reports_dir = reports_dir
        os.makedirs(reports_dir, exist_ok=True)

    def total_inventory_value(self):
        products = self.inventory.get_all()
        total = sum(p["price"] * p["quantity"] for p in products)
        return round(total, 2)

    def best_selling_products(self, top_n=5):
        sales = self.db.get_all_sales()
        totals = defaultdict(int)
        for s in sales:
            totals[s["product_name"]] += s["quantity_sold"]
        ranked = sorted(totals.items(), key=lambda x: x[1], reverse=True)
        return ranked[:top_n]

    def low_stock_alerts(self):
        return self.inventory.low_stock_products()

    def sales_summary(self):
        sales = self.db.get_all_sales()
        total_revenue = round(sum(s["total_amount"] for s in sales), 2)
        total_units_sold = sum(s["quantity_sold"] for s in sales)
        return {
            "total_transactions": len(sales),
            "total_units_sold": total_units_sold,
            "total_revenue": total_revenue,
        }

    def generate_full_report(self) -> str:
        """Builds a full text report and saves it to data/reports/. Returns the file path."""
        products = self.inventory.get_all()
        total_value = self.total_inventory_value()
        best_sellers = self.best_selling_products()
        low_stock = self.low_stock_alerts()
        summary = self.sales_summary()

        lines = []
        lines.append("=" * 50)
        lines.append("        INVENTORY MANAGEMENT REPORT")
        lines.append("=" * 50)
        lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("")

        lines.append("-- Inventory Overview --")
        lines.append(f"Total products: {len(products)}")
        lines.append(f"Total inventory value: ${total_value:,.2f}")
        lines.append("")

        lines.append("-- Sales Summary --")
        lines.append(f"Total transactions: {summary['total_transactions']}")
        lines.append(f"Total units sold: {summary['total_units_sold']}")
        lines.append(f"Total revenue: ${summary['total_revenue']:,.2f}")
        lines.append("")

        lines.append("-- Best-Selling Products --")
        if best_sellers:
            for i, (name, qty) in enumerate(best_sellers, 1):
                lines.append(f"{i}. {name} - {qty} unit(s) sold")
        else:
            lines.append("No sales recorded yet.")
        lines.append("")

        lines.append("-- Low Stock Alerts --")
        if low_stock:
            for p in low_stock:
                lines.append(
                    f"[ALERT] {p['name']} - {p['quantity']} left "
                    f"(threshold: {p['low_stock_threshold']})"
                )
        else:
            lines.append("No products are low on stock.")
        lines.append("")

        lines.append("-- Full Product List --")
        for p in products:
            lines.append(
                f"[{p['product_id']}] {p['name']} | {p['category']} | "
                f"${p['price']:.2f} | Qty: {p['quantity']} | Supplier: {p['supplier_name'] or '-'}"
            )

        report_text = "\n".join(lines)

        filename = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        path = os.path.join(self.reports_dir, filename)
        with open(path, "w", encoding="utf-8") as f:
            f.write(report_text)

        return path, report_text

    def plot_best_sellers(self, top_n=5):
        """Bonus: bar chart of best-selling products, saved as PNG."""
        import matplotlib.pyplot as plt

        best_sellers = self.best_selling_products(top_n)
        if not best_sellers:
            print("No sales data available to plot.")
            return None

        names = [b[0] for b in best_sellers]
        quantities = [b[1] for b in best_sellers]

        plt.figure(figsize=(9, 5))
        plt.bar(names, quantities, color="#2b7de9")
        plt.title("Best-Selling Products")
        plt.xlabel("Product")
        plt.ylabel("Units Sold")
        plt.xticks(rotation=30, ha="right")
        plt.tight_layout()
        plt.grid(axis="y", alpha=0.3)

        path = os.path.join(self.reports_dir, "best_sellers_chart.png")
        plt.savefig(path)
        print(f"Chart saved as: {path}")
        plt.show()
        return path
