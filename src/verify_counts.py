from sqlalchemy import text

from db import get_source_engine, get_warehouse_engine
from logger import get_logger
from main import TABLES

log = get_logger("verify_counts")


def count_rows(engine, schema, table):
    with engine.connect() as conn:
        return conn.execute(text(f"SELECT COUNT(*) FROM {schema}.{table}")).scalar()


def main():
    log.info("=== Row count check started ===")
    source, warehouse = get_source_engine(), get_warehouse_engine()
    mismatches = 0
    try:
        for table in TABLES:
            in_source = count_rows(source, "shop", table)
            in_staging = count_rows(warehouse, "staging", table)
            if in_source == in_staging:
                log.info(f"{table:<12} source {in_source:>9,}  staging {in_staging:>9,}  match")
            else:
                mismatches += 1
                log.warning(f"{table:<12} source {in_source:>9,}  staging {in_staging:>9,}  "
                            f"MISMATCH ({in_source - in_staging:+,})")
    except Exception:
        log.exception("=== Row count check FAILED ===")
        raise
    finally:
        source.dispose()
        warehouse.dispose()

    if mismatches:
        log.warning(f"=== Row count check finished: {mismatches} table(s) don't match ===")
    else:
        log.info("=== Row count check finished: all tables match ===")


if __name__ == "__main__":
    main()