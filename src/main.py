import sys
from datetime import datetime, timezone

from db import get_source_engine, get_warehouse_engine
from extract import extract_changed_rows, extract_table
from load import full_load, incremental_load
from logger import get_logger
from retry import with_retries
from run_log import read_watermark, record_run

# Small tables are loaded fully while large or changing tables are loaded incrementally by primary key.
TABLES = {
    "categories":  {"mode": "full"},
    "products":    {"mode": "full"},
    "customers":   {"mode": "incremental", "key": "customer_id"},
    "addresses":   {"mode": "incremental", "key": "address_id"},
    "orders":      {"mode": "incremental", "key": "order_id"},
    "order_items": {"mode": "incremental", "key": "order_item_id"},
    "payments":    {"mode": "incremental", "key": "payment_id"},
}
FIRST_EVER_WATERMARK = datetime(1900, 1, 1, tzinfo=timezone.utc)   

log = get_logger("main")


def load_one_table(source, warehouse, table, settings):
    """Extract and load one table, using its full or incremental settings."""
    if settings["mode"] == "full":
        return full_load(warehouse, table, extract_table(source, table))
    since = read_watermark(warehouse, table) or FIRST_EVER_WATERMARK
    return incremental_load(warehouse, table, settings["key"], extract_changed_rows(source, table, since))


def main():
    run_id = datetime.now().strftime("%Y%m%d-%H%M%S")
    log.info(f"=== Pipeline run {run_id} started ===")
    source, warehouse = get_source_engine(), get_warehouse_engine()
    failed_tables = []
    try:
        for table, settings in TABLES.items():          
            started = datetime.now(timezone.utc)
            try:
                rows = with_retries(lambda: load_one_table(source, warehouse, table, settings), table)
                seconds = (datetime.now(timezone.utc) - started).total_seconds()
                log.info(f"{table}: {settings['mode']} load, {rows:,} rows in {seconds:.1f}s")
                record_run(warehouse, run_id, table, settings["mode"], started, rows, "success")
            except Exception as error:
                failed_tables.append(table)
                log.exception(f"{table}: FAILED")
                try:
                    record_run(warehouse, run_id, table, settings["mode"], started, 0, "failed", str(error)[:500])
                except Exception:
                    log.exception("Could not write to etl.pipeline_run_log (is the warehouse down?)")
    finally:
        source.dispose()                               
        warehouse.dispose()

    if failed_tables:
        log.error(f"=== Pipeline run {run_id} finished with FAILURES: {', '.join(failed_tables)} ===")
        sys.exit(1)                                   
    log.info(f"=== Pipeline run {run_id} finished successfully ===")


if __name__ == "__main__":
    main()