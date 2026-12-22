"""Restaurant Inventory Management System.

Run locally with: python -m streamlit run app.py
"""

from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st

LOCAL_TIME = ZoneInfo("America/Los_Angeles")


class InventoryItem:
    """One ingredient in the kitchen."""

    def __init__(self, item_id, name, quantity, reorder_point, purchase_price):
        self.item_id = item_id
        self.name = name
        self.quantity = quantity
        self.reorder_point = reorder_point
        self.purchase_price = purchase_price

    def add_stock(self, qty):
        """Add stock when a delivery arrives."""
        if qty > 0:
            self.quantity += qty

    def use_stock(self, qty):
        """Deduct stock. Return False if there is not enough."""
        if qty > self.quantity:
            return False
        self.quantity -= qty
        return True

    def needs_reorder(self):
        """Return True when stock is at or below the reorder point."""
        return self.quantity <= self.reorder_point

    def total_value(self):
        """Return the dollar value of this item in stock."""
        return self.quantity * self.purchase_price


class MenuItem:
    """A dish that uses one or more ingredients."""

    def __init__(self, menu_id, name, price, ingredients):
        self.menu_id = menu_id
        self.name = name
        self.price = price
        self.ingredients = ingredients  # {item_id: quantity per serving}

    def can_sell(self, servings, inventory):
        """Return (True or False, names of ingredients that run short)."""
        missing = []
        for item_id, qty_per_serving in self.ingredients.items():
            item = inventory.get_item(item_id)
            if item is None:
                missing.append(item_id)
            elif item.quantity < qty_per_serving * servings:
                missing.append(item.name)
        return len(missing) == 0, missing

    def sell(self, servings, inventory):
        """Deduct every ingredient for a sale. Return True if it went through."""
        can, _ = self.can_sell(servings, inventory)
        if not can:
            return False
        for item_id, qty_per_serving in self.ingredients.items():
            inventory.get_item(item_id).use_stock(qty_per_serving * servings)
        return True

    def get_cost(self, inventory):
        """Return the ingredient cost of one serving."""
        cost = 0.0
        for item_id, qty in self.ingredients.items():
            item = inventory.get_item(item_id)
            if item:
                cost += qty * item.purchase_price
        return cost

    def get_profit(self, inventory):
        """Return price minus ingredient cost for one serving."""
        return self.price - self.get_cost(inventory)


class Inventory:
    """All ingredients together."""

    def __init__(self):
        self._items = {}

    def add_item(self, item):
        self._items[item.item_id] = item

    def get_item(self, item_id):
        return self._items.get(item_id)

    def get_all_items(self):
        return list(self._items.values())

    def get_low_stock(self):
        """Return items at or below their reorder point."""
        return [item for item in self._items.values() if item.needs_reorder()]

    def total_value(self):
        return sum(item.total_value() for item in self._items.values())


class Vendor:
    """A supplier."""

    def __init__(self, vendor_id, name, contact):
        self.vendor_id = vendor_id
        self.name = name
        self.contact = contact

    def get_info(self):
        return f"{self.name} | {self.contact}"


# Sample data, all invented: id, name, quantity, reorder point, unit price
SAMPLE_ITEMS = [
    ("beef", "Beef (lb)", 15.0, 5.0, 4.99),
    ("chicken", "Chicken Thigh (lb)", 18.0, 6.0, 2.79),
    ("bacon", "Bacon (lb)", 5.0, 2.0, 5.49),
    ("shrimp", "Shrimp (lb)", 3.0, 4.0, 8.99),
    ("egg", "Eggs (each)", 90.0, 30.0, 0.28),
    ("bun", "Burger Bun (each)", 50.0, 20.0, 0.39),
    ("bread", "Sandwich Bread (slice)", 60.0, 24.0, 0.18),
    ("tortilla", "Flour Tortilla (each)", 40.0, 20.0, 0.22),
    ("rice", "Rice (lb)", 40.0, 10.0, 0.89),
    ("pasta", "Pasta (lb)", 12.0, 5.0, 1.35),
    ("potato", "Potato (lb)", 30.0, 10.0, 0.79),
    ("lettuce", "Lettuce (lb)", 8.0, 3.0, 1.29),
    ("tomato", "Tomato (lb)", 6.0, 4.0, 1.49),
    ("onion", "Onion (lb)", 10.0, 4.0, 0.95),
    ("mushroom", "Mushroom (lb)", 2.0, 2.0, 3.49),
    ("avocado", "Avocado (each)", 14.0, 10.0, 0.99),
    ("cheese", "Cheese (lb)", 4.0, 2.0, 3.99),
    ("butter", "Butter (lb)", 3.0, 1.0, 4.29),
    ("cream", "Heavy Cream (qt)", 4.0, 2.0, 4.75),
    ("oil", "Cooking Oil (qt)", 8.0, 3.0, 2.95),
    ("mayo", "Mayonnaise (qt)", 1.0, 1.5, 3.85),
    ("salsa", "Salsa (qt)", 5.0, 2.0, 3.25),
]

# id, name, selling price, ingredients per serving
SAMPLE_MENUS = [
    ("burger", "Burger", 12.00,
     {"beef": 0.25, "bun": 1, "lettuce": 0.05, "tomato": 0.05, "cheese": 0.05}),
    ("salad", "Garden Salad", 8.00,
     {"lettuce": 0.20, "tomato": 0.10, "cheese": 0.05}),
    ("blt", "BLT Sandwich", 10.50,
     {"bread": 2, "bacon": 0.15, "lettuce": 0.05, "tomato": 0.10, "mayo": 0.02}),
    ("tacos", "Chicken Tacos", 11.00,
     {"tortilla": 3, "chicken": 0.30, "onion": 0.05, "avocado": 0.5, "salsa": 0.06}),
    ("alfredo", "Mushroom Alfredo", 14.00,
     {"pasta": 0.25, "mushroom": 0.15, "cream": 0.15, "butter": 0.05, "cheese": 0.08}),
    ("fried_rice", "Shrimp Fried Rice", 13.50,
     {"rice": 0.35, "shrimp": 0.25, "egg": 1, "onion": 0.08, "oil": 0.03}),
]


def initialize_demo_data():
    """Build the sample inventory, menus, and vendors."""
    inventory = Inventory()
    for row in SAMPLE_ITEMS:
        inventory.add_item(InventoryItem(*row))
    menus = {row[0]: MenuItem(*row) for row in SAMPLE_MENUS}
    vendors = {
        "v1": Vendor("v1", "Fresh Produce Co.", "produce@example.com"),
        "v2": Vendor("v2", "Meat Supplies Inc.", "meat@example.com"),
        "v3": Vendor("v3", "Dry Goods Depot", "drygoods@example.com"),
    }
    return inventory, menus, vendors


def show_table(rows):
    st.dataframe(pd.DataFrame(rows), hide_index=True)


def finish(message):
    """Save a message, then refresh so every number on the page updates."""
    st.session_state.message = message
    st.rerun()


st.set_page_config(page_title="Restaurant Inventory", layout="wide")
st.title("Restaurant Inventory Management")
st.caption("Demo with sample data. Your changes stay in your own browser session.")

# Session state keeps the data while the user clicks around
if "inventory" not in st.session_state:
    inv, menu_data, vendor_data = initialize_demo_data()
    st.session_state.inventory = inv
    st.session_state.menus = menu_data
    st.session_state.vendors = vendor_data
    st.session_state.sales_log = []

inventory = st.session_state.inventory
menus = st.session_state.menus
vendors = st.session_state.vendors

if "message" in st.session_state:
    st.success(st.session_state.message)
    del st.session_state["message"]

with st.sidebar:
    st.header("Quick Summary")
    st.metric("Total Items", len(inventory.get_all_items()))
    st.metric("Total Value", f"${inventory.total_value():,.2f}")
    st.metric("Low Stock Alerts", len(inventory.get_low_stock()))
    st.divider()
    if st.button("Reset Demo Data"):
        for key in ["inventory", "menus", "vendors", "sales_log"]:
            if key in st.session_state:
                del st.session_state[key]
        st.rerun()

tab_inventory, tab_sales, tab_reports = st.tabs(["Inventory", "Sales", "Reports"])

with tab_inventory:
    st.subheader("Current Inventory")
    show_table([{
        "Name": item.name,
        "In Stock": f"{item.quantity:.2f}",
        "Reorder Point": f"{item.reorder_point:.2f}",
        "Unit Price": f"${item.purchase_price:.2f}",
        "Total Value": f"${item.total_value():,.2f}",
        "Status": "🔴 Low" if item.needs_reorder() else "🟢 OK",
    } for item in inventory.get_all_items()])

    st.divider()
    st.subheader("Restock Item")
    with st.form("restock_form"):
        selected_id = st.selectbox(
            "Select Item",
            [item.item_id for item in inventory.get_all_items()],
            format_func=lambda x: inventory.get_item(x).name,
        )
        restock_qty = st.number_input("Quantity to Add", min_value=0.0, step=1.0)
        if st.form_submit_button("Restock"):
            if restock_qty > 0:
                item = inventory.get_item(selected_id)
                item.add_stock(restock_qty)
                finish(f"Added {restock_qty:g} to {item.name}.")
            else:
                st.error("Enter a quantity above 0.")

    st.divider()
    st.subheader("Add New Item")
    with st.form("add_item_form"):
        col1, col2 = st.columns(2)
        with col1:
            new_id = st.text_input("Item ID (for example, garlic)").strip().lower()
            new_name = st.text_input("Item Name").strip()
            new_qty = st.number_input("Initial Quantity", min_value=0.0, step=1.0)
        with col2:
            new_reorder = st.number_input("Reorder Point", min_value=0.0, step=1.0)
            new_price = st.number_input(
                "Purchase Price ($)", min_value=0.0, step=0.01, format="%.2f")
        if st.form_submit_button("Add Item"):
            if not new_id or not new_name:
                st.error("Please fill in Item ID and Item Name.")
            elif inventory.get_item(new_id):
                st.error("That Item ID already exists. Use Restock instead.")
            else:
                inventory.add_item(
                    InventoryItem(new_id, new_name, new_qty, new_reorder, new_price))
                finish(f"{new_name} added.")

with tab_sales:
    st.subheader("Record a Sale")

    # These inputs stay outside a form so the check below updates right away
    menu_choice = st.selectbox(
        "Select Menu Item", list(menus.keys()), format_func=lambda x: menus[x].name)
    servings = st.number_input("Number of Servings", min_value=1, step=1)

    selected_menu = menus[menu_choice]
    can_sell, missing = selected_menu.can_sell(servings, inventory)

    st.write("**Ingredient Check**")
    check_rows = []
    for item_id, qty_per_serving in selected_menu.ingredients.items():
        item = inventory.get_item(item_id)
        needed = qty_per_serving * servings
        check_rows.append({
            "Ingredient": item.name,
            "Needed": f"{needed:.2f}",
            "In Stock": f"{item.quantity:.2f}",
            "Status": "✅ Enough" if item.quantity >= needed else "❌ Short",
        })
    show_table(check_rows)

    revenue = selected_menu.price * servings
    cost = selected_menu.get_cost(inventory) * servings
    profit = selected_menu.get_profit(inventory) * servings
    c1, c2, c3 = st.columns(3)
    c1.metric("Revenue", f"${revenue:.2f}")
    c2.metric("Ingredient Cost", f"${cost:.2f}")
    c3.metric("Profit", f"${profit:.2f}")

    if not can_sell:
        st.error(f"Not enough stock: {', '.join(missing)}")
    if st.button("Record Sale", disabled=not can_sell):
        if selected_menu.sell(servings, inventory):
            st.session_state.sales_log.append({
                "Time": datetime.now(LOCAL_TIME).strftime("%H:%M:%S"),
                "Item": selected_menu.name,
                "Servings": servings,
                "Revenue": f"${revenue:.2f}",
                "Profit": f"${profit:.2f}",
            })
            finish(f"Sale recorded: {servings} x {selected_menu.name}. Stock updated.")

    st.divider()
    st.subheader("Sales Log")
    if st.session_state.sales_log:
        show_table(st.session_state.sales_log)
    else:
        st.info("No sales recorded yet.")

with tab_reports:
    st.subheader("Low Stock Items")
    low_stock = inventory.get_low_stock()
    if low_stock:
        show_table([{
            "Name": item.name,
            "In Stock": f"{item.quantity:.2f}",
            "Reorder Point": f"{item.reorder_point:.2f}",
        } for item in low_stock])
    else:
        st.success("All items are sufficiently stocked.")

    st.divider()
    st.metric("Total Inventory Value", f"${inventory.total_value():,.2f}")

    st.divider()
    st.subheader("Vendor Directory")
    for vendor in vendors.values():
        st.write(f"- {vendor.get_info()}")
