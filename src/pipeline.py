import logging
import time
from extract import extract_all
from transform import transform_all
from load import load_all

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s - %(message)s'
)
logger = logging.getLogger('pipeline')

def run():
    start = time.time()
    logger.info('=== Pipeline started ===')

    logger.info('--- EXTRACT ---')
    raw = extract_all()

    logger.info('--- TRANSFORM ---')
    transformed = transform_all(raw)

    logger.info('--- LOAD ---')
    load_all(transformed)

    elapsed = time.time() - start
    logger.info(f'=== Pipeline complete in {elapsed:.2f}s ===')

if __name__ == '__main__':
    run()