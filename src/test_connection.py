from sqlalchemy import text

from db import get_source_engine, get_warehouse_engine
from logger import get_logger

log = get_logger("test_connection")


def check(label, engine, sql):
    """Run one small query; log OK with the answer, or log the full error."""
    try:
        with engine.connect() as conn:          
            answer = conn.execute(text(sql)).scalar()
        log.info(f"{label} OK: {answer}")
        return True
    except Exception:
        log.exception(f"{label} FAILED")
        return False
    finally:
        engine.dispose()                         


def main():
    log.info("=== Connection test started ===")
    source_ok = check("Source: rows in shop.customers", get_source_engine(),
                      "select count(*) from shop.customers")
    warehouse_ok = check("Warehouse: connected to", get_warehouse_engine(),
                         "select current_database()")
    if source_ok and warehouse_ok:
        log.info("=== Connection test passed ===")
    else:
        log.error("=== Connection test FAILED, see the errors above ===")
        raise SystemExit(1)                       


if __name__ == "__main__":
    main()