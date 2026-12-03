from sqlalchemy import text

from logger import get_logger

log = get_logger("load")


def full_load(warehouse_engine, table, chunks):
    """Replace staging.<table> with the given chunks. All or nothing: one transaction."""
    rows_loaded = 0
    with warehouse_engine.begin() as conn:            
        conn.execute(text(f"TRUNCATE TABLE staging.{table}"))
        log.info(f"{table}: emptied staging.{table} (full load)")
        for df in chunks:
            df.to_sql(
                table,
                conn,
                schema="staging",
                if_exists="append",   
                index=False,          
                chunksize=1_000,
            )
            rows_loaded += len(df)
            log.info(f"{table}: wrote {len(df):,} rows to staging ({rows_loaded:,} so far)")
    log.info(f"{table}: committed, staging.{table} now holds {rows_loaded:,} rows")
    return rows_loaded