import json
import os

import streamlit as st


FILE_NAME = "products.json"
LOW_STOCK_LIMIT = 5


def format_currency(amount):
    return f"${amount:,.2f}"


def normalize_product(product):
    # Keep the product format consistent.
    sku = str(product.get("sku", product.get("id", ""))).strip()
    name = str(product.get("name", "")).strip()

    try:
        price = float(product.get("price", 0))
    except (TypeError, ValueError):
        price = 0.0

    try:
        qty = int(product.get("qty", product.get("stock", 0)))
    except (TypeError, ValueError):
        qty = 0

    return {
        "sku": sku,
        "name": name,
        "price": price,
        "qty": qty,
    }


def load_products():
    # Load products from the JSON file.
    if not os.path.exists(FILE_NAME):
        return []

    with open(FILE_NAME, "r", encoding="utf-8") as file:
        try:
            data = json.load(file)
        except json.JSONDecodeError:
            return []

    if not isinstance(data, list):
        return []

    return [normalize_product(product) for product in data if isinstance(product, dict)]


def save_products(products):
    # Save the updated products list back to the JSON file.
    clean_products = [normalize_product(product) for product in products]

    with open(FILE_NAME, "w", encoding="utf-8") as file:
        json.dump(clean_products, file, indent=2)


def find_product_by_sku(products, sku):
    sku = str(sku).strip().lower()

    for product in products:
        if product["sku"].lower() == sku:
            return product

    return None


def find_product(products, search_text):
    # Search by SKU or name.
    search_text = str(search_text).strip().lower()

    for product in products:
        if product["sku"].lower() == search_text:
            return product
        if product["name"].lower() == search_text:
            return product

    return None


def get_summary(products):
    total_products = len(products)
    total_stock = sum(product["qty"] for product in products)
    low_stock_items = sum(1 for product in products if product["qty"] <= LOW_STOCK_LIMIT)
    return total_products, total_stock, low_stock_items


def get_inventory_value(product):
    return product["price"] * product["qty"]


def get_total_inventory_value(products):
    return sum(get_inventory_value(product) for product in products)


def get_stock_status(qty):
    if qty <= LOW_STOCK_LIMIT:
        return "Low Stock"
    return "In Stock"


def filter_products(products, search_text, low_stock_only):
    search_text = str(search_text).strip().lower()
    filtered_products = []

    for product in products:
        matches_search = (
            not search_text
            or search_text in product["sku"].lower()
            or search_text in product["name"].lower()
        )
        matches_low_stock = not low_stock_only or product["qty"] <= LOW_STOCK_LIMIT

        if matches_search and matches_low_stock:
            filtered_products.append(product)

    return filtered_products


def add_product(products, sku, name, price, qty):
    sku = str(sku).strip()
    name = str(name).strip()

    if not sku or not name:
        return False, "SKU and name are required."

    if find_product_by_sku(products, sku):
        return False, "This SKU already exists."

    new_product = {
        "sku": sku,
        "name": name,
        "price": float(price),
        "qty": int(qty),
    }

    products.append(new_product)
    save_products(products)
    return True, f"Added product {sku}."


def add_stock(products, sku, amount):
    product = find_product_by_sku(products, sku)

    if not product:
        return False, "Product not found."

    if amount <= 0:
        return False, "Please enter a number greater than 0."

    product["qty"] += amount
    save_products(products)
    return True, f"Added {amount} stock to {product['name']}."


def sell_product(products, sku, amount):
    product = find_product_by_sku(products, sku)

    if not product:
        return False, "Product not found."

    if amount <= 0:
        return False, "Please enter a number greater than 0."

    if amount > product["qty"]:
        return False, "Not enough stock."

    product["qty"] -= amount
    save_products(products)
    return True, f"Sold {amount} of {product['name']}."


def edit_product(products, sku, name, price, qty):
    product = find_product_by_sku(products, sku)

    if not product:
        return False, "Product not found."

    name = str(name).strip()
    if not name:
        return False, "Name cannot be empty."

    product["name"] = name
    product["price"] = float(price)
    product["qty"] = int(qty)
    save_products(products)
    return True, f"Updated product {sku}."


def delete_product(products, sku):
    product = find_product_by_sku(products, sku)

    if not product:
        return False, "Product not found."

    products.remove(product)
    save_products(products)
    return True, f"Deleted product {sku}."


def product_table(products):
    if not products:
        st.info("No products found.")
        return

    table_rows = [
        {
            "SKU": product["sku"],
            "Name": product["name"],
            "Price": format_currency(product["price"]),
            "Qty": product["qty"],
            "Stock Value": format_currency(get_inventory_value(product)),
            "Stock Status": get_stock_status(product["qty"]),
        }
        for product in products
    ]

    st.dataframe(table_rows, use_container_width=True, hide_index=True)


def rerun_app():
    # Support newer and older Streamlit versions.
    if hasattr(st, "rerun"):
        st.rerun()
    else:
        st.experimental_rerun()


def init_session_state():
    if "recent_action" not in st.session_state:
        st.session_state.recent_action = "No actions yet."


def set_recent_action(message):
    st.session_state.recent_action = message


def format_product_label(product):
    if not product:
        return "Unknown product"
    return f"{product['sku']} - {product['name']}"


def main():
    st.set_page_config(page_title="Smart Inventory Dashboard", layout="wide")
    init_session_state()

    st.title("Smart Inventory Dashboard")
    st.caption("A simple beginner-friendly inventory app powered by Streamlit.")

    products = load_products()
    total_products, total_stock, low_stock_items = get_summary(products)
    total_inventory_value = get_total_inventory_value(products)

    st.subheader("Summary")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Products", total_products)
    col2.metric("Total Stock Quantity", total_stock)
    col3.metric("Low Stock Products", low_stock_items)
    col4.metric("Total Inventory Value", format_currency(total_inventory_value))

    st.divider()

    st.subheader("Search and Filter")
    search_text = st.text_input(
        "Search by SKU or product name",
        key="search_filter_text",
        placeholder="Type a SKU or product name...",
    )
    low_stock_only = st.checkbox("Show only low stock items", key="low_stock_only")
    filtered_products = filter_products(products, search_text, low_stock_only)

    st.caption(f"Showing {len(filtered_products)} of {len(products)} products.")
    if filtered_products:
        product_table(filtered_products)
    else:
        st.warning("No matching product found.")

    st.divider()

    add_col, manage_col = st.columns(2)

    with add_col:
        st.subheader("Add Product")

        with st.form("add_product_form"):
            new_sku = st.text_input("SKU", key="new_sku")
            new_name = st.text_input("Name", key="new_name")
            new_price = st.number_input("Price", min_value=0.0, step=0.5, format="%.2f", key="new_price")
            new_qty = st.number_input("Qty", min_value=0, step=1, value=0, key="new_qty")
            add_product_button = st.form_submit_button("Add Product")

        if add_product_button:
            success, message = add_product(products, new_sku, new_name, new_price, new_qty)
            if success:
                st.success(message)
                set_recent_action(message)
                rerun_app()
            else:
                st.error(message)

        st.subheader("Add Stock")

        with st.form("add_stock_form"):
            stock_sku = st.text_input("SKU", key="add_stock_sku")
            stock_amount = st.number_input("Stock amount to add", min_value=1, step=1, value=1, key="add_stock_amount")
            add_stock_button = st.form_submit_button("Add Stock")

        if add_stock_button:
            if not stock_sku.strip():
                st.error("SKU is required.")
            else:
                success, message = add_stock(products, stock_sku, int(stock_amount))
                if success:
                    st.success(message)
                    set_recent_action(message)
                    rerun_app()
                else:
                    st.error(message)

        st.subheader("Sell Product")

        with st.form("sell_product_form"):
            sell_sku = st.text_input("SKU", key="sell_sku")
            sell_amount = st.number_input("Quantity to sell", min_value=1, step=1, value=1, key="sell_amount")
            sell_button = st.form_submit_button("Sell Product")

        if sell_button:
            if not sell_sku.strip():
                st.error("SKU is required.")
            else:
                success, message = sell_product(products, sell_sku, int(sell_amount))
                if success:
                    st.success(message)
                    set_recent_action(message)
                    rerun_app()
                else:
                    st.error(message)

    with manage_col:
        st.subheader("Edit Product")

        if products:
            edit_sku = st.selectbox(
                "Select product",
                [product["sku"] for product in products],
                key="edit_sku",
                format_func=lambda sku: format_product_label(find_product_by_sku(products, sku)),
            )
            edit_product_data = find_product_by_sku(products, edit_sku)

            if edit_product_data:
                with st.form("edit_product_form"):
                    edit_name = st.text_input("Name", value=edit_product_data["name"], key="edit_name")
                    edit_price = st.number_input(
                        "Price",
                        min_value=0.0,
                        step=0.5,
                        format="%.2f",
                        value=float(edit_product_data["price"]),
                        key="edit_price",
                    )
                    edit_qty = st.number_input(
                        "Qty",
                        min_value=0,
                        step=1,
                        value=int(edit_product_data["qty"]),
                        key="edit_qty",
                    )
                    edit_button = st.form_submit_button("Save Changes")

                if edit_button:
                    success, message = edit_product(products, edit_sku, edit_name, edit_price, edit_qty)
                    if success:
                        st.success(message)
                        set_recent_action(message)
                        rerun_app()
                    else:
                        st.error(message)
        else:
            st.info("No products to edit.")

        st.subheader("Delete Product")

        if products:
            delete_sku = st.selectbox(
                "Select product to delete",
                [product["sku"] for product in products],
                key="delete_sku",
                format_func=lambda sku: format_product_label(find_product_by_sku(products, sku)),
            )

            with st.form("delete_product_form"):
                confirm_delete = st.checkbox("I confirm that I want to delete this product.", key="confirm_delete")
                delete_button = st.form_submit_button("Delete Product")

            if delete_button:
                if not confirm_delete:
                    st.warning("Please confirm deletion first.")
                else:
                    success, message = delete_product(products, delete_sku)
                    if success:
                        st.success(message)
                        set_recent_action(message)
                        rerun_app()
                    else:
                        st.error(message)
        else:
            st.info("No products to delete.")

        st.subheader("Check One Product")

        check_text = st.text_input("Search by SKU or name", key="check_product")
        if st.button("Check Product", key="check_product_button"):
            product = find_product(products, check_text)
            if product:
                st.success("Product found.")
                st.write(f"**SKU:** {product['sku']}")
                st.write(f"**Name:** {product['name']}")
                st.write(f"**Price:** {format_currency(product['price'])}")
                st.write(f"**Qty:** {product['qty']}")
                st.write(f"**Stock Value:** {format_currency(get_inventory_value(product))}")
                stock_status = get_stock_status(product["qty"])
                if stock_status == "Low Stock":
                    st.warning(stock_status)
                else:
                    st.info(stock_status)
            else:
                st.warning("Product not found.")

        st.subheader("Recent Action")
        st.info(st.session_state.recent_action)


if __name__ == "__main__":
    main()
