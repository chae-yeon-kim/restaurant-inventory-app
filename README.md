# Restaurant Inventory Management System

A small web app that tracks restaurant ingredients, deducts stock with every sale, and flags items to reorder.

**Live demo:** https://cyk-inventory.streamlit.app/

## The problem

Small restaurants often count stock by hand and find out too late that an ingredient has run out. This app links each menu item to its ingredients, so recording a sale updates the stock right away.

## What it does

- **Inventory:** shows quantity, reorder point, unit price, and value for each ingredient, with a Low or OK status
- **Sales:** checks ingredients before a sale, shows revenue, cost, and profit, then deducts stock
- **Reports:** lists low stock items, total inventory value, and vendors

The demo opens with 22 sample ingredients and 6 menu items. All data is invented.

## Screenshots

### Inventory

![Current inventory with low-stock status](screenshots/inventory.png)

### Restock and add items

![Forms to restock and add new items](screenshots/restock-and-add-item.png)

### Sales

![Sales tab with ingredient check and profit preview](screenshots/sales.png)

### Reports

![Low-stock items, inventory value, and vendor list](screenshots/reports.png)

## How it is built

The code uses four classes:

| Class | Role |
|---|---|
| `InventoryItem` | One ingredient, its quantity, price, and reorder point |
| `MenuItem` | One dish, its ingredients per serving, cost, and profit |
| `Inventory` | All ingredients together, low stock list, and total value |
| `Vendor` | Supplier contact details |

## Run it on your computer

1. Install the packages: `pip install -r requirements.txt`
2. Start the app: `python -m streamlit run app.py`

## Limits

- Data resets when the browser session ends, because there is no database yet.
- There is no login, and vendors are not linked to ingredients.

## Author

Chaeyeon Kim. Started as a course project for MISM665 Object Oriented Programming in Python, Stanton University (Jan-Mar 2026).

## Tools

Python, Streamlit, pandas
