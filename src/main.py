import time

from db import get_source_engine, get_warehouse_engine
from extract import extract_table
from load import full_load
from logger import get_logger

TABLES = ["categories", "customers", "addresses", "products", "orders", "order_items", "payments"]

log = get_logger("main")


def main():
    log.info("=== Pipeline run started ===")
    source = get_source_engine()
    warehouse = get_warehouse_engine()
    try:
        for table in TABLES:                       
            started = time.time()
            rows = full_load(warehouse, table, extract_table(source, table))
            log.info(f"{table}: full load, {rows} rows in {time.time() - started:.1f}s")
        log.info("=== Pipeline run finished successfully ===")
    except Exception:
        log.exception("=== Pipeline run FAILED ===")   
        raise                                          
    finally:
        source.dispose()                               
        warehouse.dispose()


if __name__ == "__main__":
    main()