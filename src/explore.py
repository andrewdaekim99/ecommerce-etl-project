import csv
import os

DATA_DIR = "data/raw"

def explore_file(filename):
    filepath = os.path.join(DATA_DIR, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    print(f'\n=== {filename} ===')
    print(f'Row count: {len(rows)}')
    print(f'Columns: {list(rows[0].keys())}')
    print('\nFirst row sample:')
    for key, val in rows[0].items():
        print(f'    {key}: {repr(val)}')

    # Count nulls/empty values per column
    null_counts = {}
    for col in rows[0].keys():
        null_counts[col] = sum(1 for r in rows if not r[col].strip())
    print('\nNull/empty counts:')
    for col, count in null_counts.items():
        if count > 0:
            print(f' {col}: {count} ({count/len(rows)*100: .1f}%)')

files = [
    'olist_orders_dataset.csv',
    'olist_order_items_dataset.csv',
    'olist_products_dataset.csv',
    'olist_sellers_dataset.csv',
    'olist_customers_dataset.csv',
    'olist_order_payments_dataset.csv',
]

for f in files:
    explore_file(f)
