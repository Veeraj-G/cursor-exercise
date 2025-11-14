import argparse
import sqlite3
from pathlib import Path

DB_PATH = Path('ecommerce.db')

SQL_QUERY = '''
SELECT c.name AS customer_name, p.name AS product_name
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
JOIN products p ON p.product_id = oi.product_id
WHERE {condition}
ORDER BY p.name
'''

def parse_args():
    parser = argparse.ArgumentParser(description='List products ordered by a customer')
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--customer-id', type=int, help='Customer ID to filter on')
    group.add_argument('--customer-name', type=str, help='Customer name to filter on (case sensitive)')
    parser.add_argument('--db', type=Path, default=DB_PATH, help='Path to ecommerce.db')
    return parser.parse_args()

def fetch_products(conn, condition, param):
    cur = conn.cursor()
    cur.execute(SQL_QUERY.format(condition=condition), (param,))
    rows = cur.fetchall()
    return rows

def main():
    args = parse_args()
    if not args.customer_id and not args.customer_name:
        raise SystemExit('Provide --customer-id or --customer-name')

    if args.customer_id:
        condition = 'c.customer_id = ?'
        param = args.customer_id
    else:
        condition = 'c.name = ?'
        param = args.customer_name

    if not args.db.exists():
        raise SystemExit(f"Database not found: {args.db}")

    conn = sqlite3.connect(args.db)
    try:
        rows = fetch_products(conn, condition, param)
    finally:
        conn.close()

    if not rows:
        print('No matching orders found.')
        return

    customer_name = rows[0][0]
    products = [row[1] for row in rows]
    print(f"Customer: {customer_name}")
    print('Products:')
    for name in products:
        print(f" - {name}")

if __name__ == '__main__':
    main()
