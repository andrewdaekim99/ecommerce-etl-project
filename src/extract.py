import csv
import os
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s'
)
logger = logging.getLogger(__name__)

DATA_DIR = os.path.join(os.path.dirname(__file__), '../data/raw')

def extract_csv(filename):
    """
    Read a CSV file and return a list of dicts.
    Each dict represents one row, keyed by column header.
    """
    filepath = os.path.join(DATA_DIR, filename)
    if not os.path.exists(filepath):
        raise FileNotFoundError(f'Source file not found: {filepath}')

    rows = []
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(dict(row))

    logger.info(f'Extracted {len(rows)} rows from {filename}')
    return rows

def extract_all():
    """Extract all source files and return as a dict of lists."""
    return {
        'orders':    extract_csv('olist_orders_dataset.csv'),
        'items':     extract_csv('olist_order_items_dataset.csv'),
        'products':  extract_csv('olist_products_dataset.csv'),
        'sellers':   extract_csv('olist_sellers_dataset.csv'),
        'customers': extract_csv('olist_customers_dataset.csv'),
        'payments':  extract_csv('olist_order_payments_dataset.csv'),
        'reviews':   extract_csv('olist_order_reviews_dataset.csv'),
    }

if __name__ == '__main__':
    data = extract_all()
    for name, rows in data.items():
        print(f'{name}: {len(rows)} rows')