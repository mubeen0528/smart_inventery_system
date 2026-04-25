# Smart Inventory System

A small beginner-friendly Streamlit inventory dashboard.

## Features

- Loads products from `products.json`
- Shows a summary at the top:
  - Total products
  - Total stock quantity
  - Low stock products count
- Shows total inventory value at the top
- Searches products by SKU or product name
- Shows a `Low Stock` label when quantity is `5` or less
- Displays money values clearly with currency formatting
- Adds products, stock, and sales
- Edits and deletes products
- Checks one product by SKU or name
- Updates `products.json` after changes

## How to run

Install the dependency:

```bash
pip install -r requirements.txt
```

Run the app:

```bash
streamlit run app.py
```

## Notes

- Product data keeps the same structure: `sku`, `name`, `price`, and `qty`.
- The app stays simple and beginner-friendly.
