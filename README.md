# 📦 Inventory Management System with Reporting

A CLI-based Python application that tracks products, stock levels, and
sales using an SQLite database, with a full reporting system
(inventory value, best-sellers, low-stock alerts, sales summaries) and
bonus matplotlib charts.

## 🎥 Demo Video

Watch here: [Demo Video Link](https://drive.google.com/file/d/1WnXT-XrJuW-Y9RL4Trl3MlYAlwerAF8t/view?usp=sharing)

## 📁 Project Structure

```
inventory_management/
├── main.py            # CLI menu / entry point
├── db_manager.py        # ALL SQLite queries (parameterized, injection-safe)
├── inventory.py          # Product CRUD + stock operations + validation
├── sales.py               # Sales transactions, auto-updates inventory
├── reports.py              # Reports (text) + bonus matplotlib charts
├── requirements.txt
├── data/
│   ├── sample_inventory.db   # Pre-populated sample database (5 products, 5 sales)
│   └── sample_report.txt      # Example generated report
└── README.md
```

## ⚙️ 1. Setup

```bash
cd inventory_management

# (Recommended) create a virtual environment
python -m venv venv
source venv/bin/activate      # On Windows: venv\Scripts\activate

# Install dependencies (only matplotlib is external)
pip install -r requirements.txt
```

## ▶️ 2. Run the App

```bash
python main.py
```

On first run, a fresh empty database is created at `data/inventory.db`.
To explore pre-made demo data instead, copy `data/sample_inventory.db`
over `data/inventory.db` before running.

Menu:

```
1. Add Product
2. Update Stock
3. Sell Product
4. View Inventory
5. Generate Reports
6. Search Product
7. Delete Product
8. Exit
```

- **Add Product** – name, category, price, quantity, supplier info, and
  a low-stock threshold (alerts trigger at or below this number).
- **Update Stock** – either add new stock (shipment arrived) or set an
  exact quantity (manual correction).
- **Sell Product** – records a sale and automatically reduces stock;
  blocks the sale if there isn't enough stock.
- **View Inventory** – lists every product with price, quantity, supplier.
- **Generate Reports** – full text report (saved to file), inventory
  value, best-sellers, low-stock alerts, sales summary, or a
  best-sellers bar chart.
- **Search Product** – case-insensitive search by name or category.
- **Delete Product** – removes a product (confirmation required).

## 🗄 Database Schema

**`products` table**
| Column               | Type    | Notes                          |
|----------------------|---------|----------------------------------|
| product_id           | INTEGER | Primary key, auto-increment      |
| name                 | TEXT    |                                  |
| category             | TEXT    |                                  |
| price                | REAL    | Must be >= 0                     |
| quantity             | INTEGER | Must be >= 0                     |
| supplier_name        | TEXT    |                                  |
| supplier_contact     | TEXT    |                                  |
| low_stock_threshold  | INTEGER | Default 5                        |
| created_at           | TEXT    | Timestamp                       |

**`sales` table**
| Column          | Type    | Notes                    |
|-----------------|---------|--------------------------|
| sale_id         | INTEGER | Primary key               |
| product_id      | INTEGER | Foreign key to products    |
| product_name    | TEXT    | Snapshot at time of sale    |
| quantity_sold   | INTEGER |                            |
| unit_price      | REAL    | Snapshot at time of sale     |
| total_amount    | REAL    |                            |
| timestamp       | TEXT    |                            |

## 🛡 Validation & Error Handling

- Prices and quantities can never be negative — rejected with a clear
  error before touching the database.
- Selling more units than are in stock is blocked with a specific
  error message (shows exactly how many are available).
- Stock can never go below 0, even via direct adjustment.
- All SQL queries are parameterized (no string concatenation) to
  prevent SQL injection.
- Case-insensitive search means "mouse", "Mouse", and "MOUSE" all
  return the same results.

## 📊 Sample Report

See `data/sample_report.txt` for an example of the full report output,
generated from the sample database (5 products, 5 sales transactions).

## 🌟 Bonus Features Included

- Best-sellers bar chart via matplotlib (saved as PNG + shown on screen)
- Low-stock auto-alert system (configurable per-product threshold)
- Supplier info tracked per product (name + contact)
- Full timestamped report files saved under `data/reports/`

## 🚀 Possible Extensions

- Tkinter GUI dashboard
- Barcode scanning/generation simulation
- Purchase order tracking (separate from sales)
- Multi-warehouse/location support

## 📄 License

Free to use for learning and educational purposes.
