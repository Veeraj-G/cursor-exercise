import csv
import sqlite3
from pathlib import Path

DB_NAME = 'ecommerce.db'
CSV_FILES = {
    'categories': {
        'file': 'categories.csv',
        'columns': ['category_id', 'category_name'],
        'schema': '''
            CREATE TABLE IF NOT EXISTS categories (
                category_id INTEGER PRIMARY KEY,
                category_name TEXT NOT NULL
            )
        '''
    },
    'products': {
        'file': 'products.csv',
        'columns': ['product_id', 'name', 'price', 'category_id'],
        'schema': '''
            CREATE TABLE IF NOT EXISTS products (
                product_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                price REAL NOT NULL,
                category_id INTEGER NOT NULL,
                FOREIGN KEY (category_id) REFERENCES categories(category_id)
            )
        '''
    },
    'customers': {
        'file': 'customers.csv',
        'columns': ['customer_id', 'name', 'email'],
        'schema': '''
            CREATE TABLE IF NOT EXISTS customers (
                customer_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL
            )
        '''
    },
    'orders': {
        'file': 'orders.csv',
        'columns': ['order_id', 'customer_id', 'order_date'],
        'schema': '''
            CREATE TABLE IF NOT EXISTS orders (
                order_id INTEGER PRIMARY KEY,
                customer_id INTEGER NOT NULL,
                order_date TEXT NOT NULL,
                FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
            )
        '''
    },
    'order_items': {
        'file': 'order_items.csv',
        'columns': ['order_item_id', 'order_id', 'product_id', 'quantity'],
        'schema': '''
            CREATE TABLE IF NOT EXISTS order_items (
                order_item_id INTEGER PRIMARY KEY,
                order_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders(order_id),
                FOREIGN KEY (product_id) REFERENCES products(product_id)
            )
        '''
    }
}


def ensure_tables(cursor):
    for config in CSV_FILES.values():
        cursor.execute(config['schema'])


def load_csv_rows(file_path, columns):
    with open(file_path, newline='', encoding='utf-8') as fh:
        reader = csv.DictReader(fh)
        rows = []
        for row in reader:
            ordered = []
            for col in columns:
                value = row[col]
                if col.endswith('_id') or col == 'quantity':
                    ordered.append(int(value))
                elif col == 'price':
                    ordered.append(float(value))
                else:
                    ordered.append(value)
            rows.append(tuple(ordered))
        return rows


def main():
    base = Path('.')
    db_path = base / DB_NAME
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.cursor()
        ensure_tables(cur)
        # clear existing data to avoid duplicates on re-run
        for table in CSV_FILES:
            cur.execute(f'DELETE FROM {table}')
        for table, config in CSV_FILES.items():
            file_path = base / config['file']
            rows = load_csv_rows(file_path, config['columns'])
            placeholders = ', '.join('?' for _ in config['columns'])
            insert_sql = f"INSERT INTO {table} ({', '.join(config['columns'])}) VALUES ({placeholders})"
            cur.executemany(insert_sql, rows)
        conn.commit()
    finally:
        conn.close()


if __name__ == '__main__':
    main()
