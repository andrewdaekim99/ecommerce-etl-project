from ast import parse
import logging
from transform_helpers import parse_timestamp, clean_string, parse_decimal, parse_int

logger = logging.getLogger(__name__)

def transform_customers(raw_rows):
    cleaned = []
    skipped = 0
    for row in raw_rows:
        customer_id = clean_string(row.get('customer_id'))
        if not customer_id:
            skipped += 1
            continue # can't load a row without a primary key
        cleaned.append({
            'customer_id': customer_id,
            'customer_city': clean_string(row.get('customer_city')),
            'customer_state': clean_string(row.get('customer_state')),
        })
    logger.info(f'customers: {len(cleaned)} valid, {skipped} skipped')
    return cleaned

def transform_sellers(raw_rows):
    cleaned = []
    skipped = 0
    for row in raw_rows:
        seller_id = clean_string(row.get('seller_id'))
        if not seller_id:
            skipped += 1
            continue
        cleaned.append({
            'seller_id': seller_id,
            'seller_city': clean_string(row.get('seller_city')),
            'seller_state': clean_string(row.get('seller_state')),
        })
    logger.info(f'sellers: {len(cleaned)} valid, {skipped} skipped')
    return cleaned

def transform_products(raw_rows):
    cleaned = []
    skipped = 0
    for row in raw_rows:
        product_id = clean_string(row.get('product_id'))
        if not product_id:
            skipped += 1
            continue
        cleaned.append({
            'product_id': product_id,
            'category_name': clean_string(row.get('product_category_name')),
            'name_length': parse_int(row.get('product_name_lenght')),
            'description_length': parse_int(row.get('product_description_lenght')),
            'photos_qty': parse_int(row.get('product_photos_qty')),
            'weight_g': parse_decimal(row.get('product_weight_g')),
        })
    logger.info(f'products: {len(cleaned)} valid, {skipped} skipped')
    return cleaned

def transform_orders(raw_rows):
    cleaned = []
    skipped = 0
    valid_statuses = {
        'created', 'approved', 'processing', 'invoiced',
        'shipped', 'delivered', 'unavailable', 'canceled'
    }
    for row in raw_rows:
        order_id = clean_string(row.get('order_id'))
        customer_id = clean_string(row.get('customer_id'))
        status = clean_string(row.get('order_status'))
        if not order_id or not customer_id or not status:
            skipped += 1
            continue
        if status not in valid_statuses:
            logger.warning(f'Unknown status "{status}" for order {order_id} - loading anyway')
        cleaned.append({
            'order_id': order_id,
            'customer_id': customer_id,
            'order_status': status,
            'purchase_timestamp': parse_timestamp(row.get('order_purchase_timestamp')),
            'approved_timestamp': parse_timestamp(row.get('order_approved_at')),
            'delivered_timestamp': parse_timestamp(row.get('order_delivered_customer_date')),
            'estimated_delivery': parse_timestamp(row.get('order_estimated_deliver_date')),
        })
    logger.info(f'orders: {len(cleaned)} valid, {skipped} skipped')
    return cleaned

def transform_order_items(raw_rows):
    cleaned = []
    skipped = 0
    for row in raw_rows:
        order_id = clean_string(row.get('order_id'))
        product_id = clean_string(row.get('product_id'))
        seller_id = clean_string(row.get('seller_id'))
        price = parse_decimal(row.get('price'))
        if not order_id or not product_id or price is None:
            skipped += 1
            continue
        cleaned.append({
            'order_id': order_id,
            'order_item_seq': parse_int(row.get('order_item_id')),
            'product_id': product_id,
            'seller_id': seller_id,
            'price': price,
            'freight_value': parse_decimal(row.get('freight_value')),
        })
    logger.info(f'order_items: {len(cleaned)} valid, {skipped} skipped')
    return cleaned

def transform_payments(raw_rows):
    cleaned = []
    for row in raw_rows:
        order_id = clean_string(row.get('order_id'))
        if not order_id:
            continue
        cleaned.append({
            'order_id': order_id,
            'payment_seq': parse_int(row.get('payment_sequential')),
            'payment_type': clean_string(row.get('payment_type')),
            'installments': parse_int(row.get('payment_installments')),
            'payment_value': parse_decimal(row.get('payment_value')),
        })
    logger.info(f'payments: {len(cleaned)} rows transformed')
    return cleaned

def transform_reviews(raw_rows):
    cleaned = []
    for row in raw_rows:
        review_id = clean_string(row.get('review_id'))
        order_id = clean_string(row.get('order_id'))
        score = parse_int(row.get('review_score'))
        if not review_id or not order_id:
            continue
        cleaned.append({
            'review_id': review_id,
            'order_id': order_id,
            'review_score': score,
            'review_comment': clean_string(row.get('review_coimment_message')),
        })
    logger.info(f'reviews: {len(cleaned)} rows transformed')
    return cleaned

def transform_all(raw):
    return {
        'customers': transform_customers(raw['customers']),
        'sellers': transform_sellers(raw['sellers']),
        'products': transform_products(raw['products']),
        'orders': transform_orders(raw['orders']),
        'items': transform_order_items(raw['items']),
        'payments': transform_payments(raw['payments']),
        'reviews': transform_reviews(raw['reviews']),
    }