import sqlite3
from pathlib import Path

DB_NAME = Path(__file__).resolve().parent / "sales.db"



def create_database():

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Create customers table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        customer_id INTEGER PRIMARY KEY,
        name TEXT,
        city TEXT,
        email TEXT
    )
    """)

    # Create products table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        product_id INTEGER PRIMARY KEY,
        product_name TEXT,
        category TEXT,
        price REAL
    )
    """)

    # Create orders table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        order_id INTEGER PRIMARY KEY,
        customer_id INTEGER,
        product_id INTEGER,
        quantity INTEGER,
        order_date TEXT,
        status TEXT,
        FOREIGN KEY(customer_id) REFERENCES customers(customer_id),
        FOREIGN KEY(product_id) REFERENCES products(product_id)
    )
    """)

    # Insert sample customers
    cursor.executemany("""
    INSERT OR IGNORE INTO customers
    VALUES (?, ?, ?, ?)
    """, [
        (1, "Aarav", "Surat", "aarav@example.com"),
        (2, "Diya", "Mumbai", "diya@example.com"),
        (3, "Rohan", "Delhi", "rohan@example.com"),
        (4, "Meera", "Surat", "meera@example.com"),
        (5, "Kabir", "Pune", "kabir@example.com")
    ])

    # Insert sample products
    cursor.executemany("""
    INSERT OR IGNORE INTO products
    VALUES (?, ?, ?, ?)
    """, [
        (1, "Laptop", "Electronics", 55000),
        (2, "Headphones", "Electronics", 2500),
        (3, "Office Chair", "Furniture", 7000),
        (4, "Keyboard", "Accessories", 1500),
        (5, "Monitor", "Electronics", 12000)
    ])

    # Insert sample orders
    cursor.executemany("""
    INSERT OR IGNORE INTO orders
    VALUES (?, ?, ?, ?, ?, ?)
    """, [
        (1, 1, 1, 1, "2026-01-05", "Delivered"),
        (2, 2, 2, 2, "2026-01-07", "Delivered"),
        (3, 3, 3, 1, "2026-01-10", "Pending"),
        (4, 1, 5, 2, "2026-02-02", "Delivered"),
        (5, 4, 4, 3, "2026-02-05", "Delivered"),
        (6, 5, 1, 1, "2026-02-12", "Cancelled"),
        (7, 2, 3, 2, "2026-03-01", "Delivered"),
        (8, 3, 2, 1, "2026-03-04", "Delivered"),
        (9, 4, 5, 1, "2026-03-10", "Pending"),
        (10, 5, 4, 2, "2026-03-15", "Delivered")
    ])

    conn.commit()
    conn.close()

    print("Sales database created successfully!")


if __name__ == "__main__":
    create_database()
