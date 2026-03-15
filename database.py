import sqlite3
import os

# This function creates our database and fills it with sample data
def init_database():
    # Creates a file called ecommerce.db in our project folder
    # If it already exists, just connects to it
    conn = sqlite3.connect('ecommerce.db')
    cursor = conn.cursor()

    # Create products table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            stock INTEGER NOT NULL
        )
    ''')

    # Create customers table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            city TEXT NOT NULL,
            joined DATE NOT NULL
        )
    ''')

    # Create orders table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY,
            customer_id INTEGER,
            product_id INTEGER,
            quantity INTEGER,
            total_price REAL,
            order_date DATE,
            status TEXT,
            FOREIGN KEY (customer_id) REFERENCES customers(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
    ''')

    # Create inventory table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY,
            product_id INTEGER,
            warehouse TEXT,
            qty INTEGER,
            last_updated DATE,
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
    ''')

    # Insert sample products (only if table is empty)
    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        products = [
            (1, 'Wireless Headphones', 'Electronics', 149.99, 45),
            (2, 'Running Shoes', 'Sports', 89.99, 120),
            (3, 'Coffee Maker', 'Kitchen', 79.99, 30),
            (4, 'Yoga Mat', 'Sports', 34.99, 200),
            (5, 'Smart Watch', 'Electronics', 299.99, 25),
            (6, 'Blender Pro', 'Kitchen', 59.99, 60),
            (7, 'Gaming Mouse', 'Electronics', 49.99, 80),
            (8, 'Protein Powder', 'Health', 44.99, 150),
            (9, 'Desk Lamp', 'Office', 39.99, 70),
            (10, 'Backpack', 'Travel', 69.99, 90),
        ]
        cursor.executemany(
            "INSERT INTO products VALUES (?,?,?,?,?)", products)

    # Insert sample customers
    cursor.execute("SELECT COUNT(*) FROM customers")
    if cursor.fetchone()[0] == 0:
        customers = [
            (1, 'Alice Johnson', 'alice@email.com', 'Mumbai', '2023-01-15'),
            (2, 'Raj Patel', 'raj@email.com', 'Delhi', '2023-03-20'),
            (3, 'Sarah Chen', 'sarah@email.com', 'Bangalore', '2022-11-08'),
            (4, 'Mohammed Ali', 'moh@email.com', 'Chennai', '2023-06-12'),
            (5, 'Priya Sharma', 'priya@email.com', 'Pune', '2023-09-01'),
        ]
        cursor.executemany(
            "INSERT INTO customers VALUES (?,?,?,?,?)", customers)

    # Insert sample orders
    cursor.execute("SELECT COUNT(*) FROM orders")
    if cursor.fetchone()[0] == 0:
        orders = [
            (1, 1, 1, 2, 299.98, '2024-01-10', 'delivered'),
            (2, 2, 5, 1, 299.99, '2024-01-22', 'delivered'),
            (3, 3, 2, 3, 269.97, '2024-02-05', 'delivered'),
            (4, 1, 3, 1, 79.99, '2024-02-15', 'delivered'),
            (5, 4, 7, 2, 99.98, '2024-03-01', 'shipped'),
            (6, 5, 1, 1, 149.99, '2024-03-10', 'delivered'),
            (7, 2, 8, 4, 179.96, '2024-03-20', 'delivered'),
            (8, 3, 5, 1, 299.99, '2024-04-01', 'processing'),
            (9, 1, 4, 2, 69.98, '2024-04-15', 'delivered'),
            (10, 4, 6, 2, 119.98, '2024-05-01', 'delivered'),
            (11, 5, 9, 3, 119.97, '2024-05-20', 'delivered'),
            (12, 2, 10, 1, 69.99, '2024-06-05', 'shipped'),
            (13, 3, 1, 1, 149.99, '2024-07-10', 'delivered'),
            (14, 1, 5, 1, 299.99, '2024-08-01', 'delivered'),
            (15, 5, 2, 2, 179.98, '2024-09-15', 'delivered'),
        ]
        cursor.executemany(
            "INSERT INTO orders VALUES (?,?,?,?,?,?,?)", orders)

    # Insert inventory
    cursor.execute("SELECT COUNT(*) FROM inventory")
    if cursor.fetchone()[0] == 0:
        inventory = [
            (1, 1, 'WH-North', 20, '2024-09-01'),
            (2, 1, 'WH-South', 25, '2024-09-01'),
            (3, 2, 'WH-North', 120, '2024-09-01'),
            (4, 3, 'WH-East', 30, '2024-09-01'),
            (5, 5, 'WH-North', 25, '2024-09-01'),
            (6, 7, 'WH-West', 80, '2024-09-01'),
            (7, 8, 'WH-East', 150, '2024-09-01'),
        ]
        cursor.executemany(
            "INSERT INTO inventory VALUES (?,?,?,?,?)", inventory)

    conn.commit()
    conn.close()
    print("Database ready!")

# This runs when we execute this file directly
if __name__ == "__main__":
    init_database()


