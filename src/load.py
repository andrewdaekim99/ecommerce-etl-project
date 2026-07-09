import logging
import psycopg2.extras
from db import get_connection

logger = logging.getLogger(__name__)

def bulk_upsert(conn, table, rows, conflict_column):
    """
    Insert rows into a table. On conflict with the primary key,
    skip the row (do nothing). This makes the pipeline idempotent -
    safe to run multiple times without creating duplicates.
    """
    if not rows:
        logger.info(f'{table}: no rows to load')
        return

    columns = list(rows[0].keys())
    col_str = ', '.join(columns)
    placeholder_str = ', '.join(['%s'] * len(columns))

    sql = (
        f'INSERT INTO {table} ({col_str}) '
        f'VALUES ({placeholder_str}) '
        f'ON CONFLICT ({conflict_column}) DO NOTHING'
    )

    values = [tuple(row[c] for c in columns) for row in rows]

    cursor = conn.cursor()
    psycopg2.extras.execute_batch(cursor, sql, values, page_size=500)
    conn.commit()
    logger.info(f'{table}: loaded {len(rows)} rows')
    cursor.close()

def load_all(transformed):
    conn = get_connection()
    try:
        # Order matters - load parent tables before child tables
        # (foreign keys require the referenced row to exist first)
        bulk_upsert(conn, 'customers', transformed['customers'], 'customer_id')
        bulk_upsert(conn, 'sellers', transformed['sellers'], 'seller_id')
        bulk_upsert(conn, 'products', transformed['products'], 'product_id')
        bulk_upsert(conn, 'orders', transformed['orders'], 'order_id')
        # order_items has composite PK - handle separately
        load_order_items(conn, transformed['items'])
        load_order_payments(conn, transformed['payments'])
        load_order_reviews(conn, transformed['reviews'])
    except Exception as e:
        conn.rollback()
        logger.error(f'Load failed, rolling back: {e}')
        raise
    finally:
        conn.close()

def load_order_items(conn, rows):
    if not rows:
        return
    sql = '''
        INSERT INTO order_items
            (order_id, order_item_seq, product_id, seller_id, price, freight_value)
        VALUES (%s, %s, %s, %s, %s, %s)
        ON CONFLICT (order_id, order_item_seq) DO NOTHING
    '''
    values = [(r['order_id'], r['order_item_seq'], r['product_id'],
                r['seller_id'], r['price'], r['freight_value']) for r in rows]
    cursor = conn.cursor()
    psycopg2.extras.execute_batch(cursor, sql, values, page_size=500)
    conn.commit()
    logger.info(f'order_items: loaded {len(rows)} rows')
    cursor.close()

def load_order_payments(conn, rows):
    if not rows:
        return
    sql = '''
        INSERT INTO order_payments
            (order_id, payment_seq, payment_type, installments, payment_value)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (order_id, payment_seq) DO NOTHING
    '''
    values = [(r['order_id'], r['payment_seq'], r['payment_type'],
               r['installments'], r['payment_value']) for r in rows]
    cursor = conn.cursor()
    psycopg2.extras.execute_batch(cursor, sql, values, page_size=500)
    conn.commit()
    logger.info(f'order_payments: loaded {len(rows)} rows')
    cursor.close()

def load_order_reviews(conn, rows):
    if not rows:
        return
    sql = '''
        INSERT INTO order_reviews
            (review_id, order_id, review_score, review_comment)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (review_id, order_id) DO NOTHING
    '''
    values = [(r['review_id'], r['order_id'], r['review_score'],
               r['review_comment']) for r in rows]
    cursor = conn.cursor()
    psycopg2.extras.execute_batch(cursor, sql, values, page_size=500)
    conn.commit()
    logger.info(f'order_reviews: loaded {len(rows)} rows')
    cursor.close()