import pandas as pd
from sqlalchemy import text

from logger import get_logger

log = get_logger("extract")


def _read_in_chunks(source_engine, table, query, params, chunksize):
    """Run a query on the source and yield the result one DataFrame chunk at a time, logging progress."""
    rows_read = 0
    with source_engine.connect().execution_options(stream_results=True) as conn:
        for number, chunk in enumerate(pd.read_sql(query, conn, params=params, chunksize=chunksize), start=1):
            rows_read += len(chunk)
            log.info(f"{table}: read chunk {number} ({len(chunk):,} rows, {rows_read:,} so far)")
            yield chunk
    log.info(f"{table}: finished reading, {rows_read:,} rows in total")


def extract_table(source_engine, table, chunksize=10_000):
    """Full extract: every row of shop.<table>."""
    log.info(f"{table}: reading ALL rows from source in chunks of {chunksize:,}")
    query = text(f"SELECT * FROM shop.{table}")
    yield from _read_in_chunks(source_engine, table, query, {}, chunksize)


def extract_changed_rows(source_engine, table, since, chunksize=10_000):
    """Incremental extract: only rows created or updated at or after the watermark `since`."""
    log.info(f"{table}: reading rows changed since {since} in chunks of {chunksize:,}")
    query = text(f"""
        SELECT * FROM shop.{table}
        WHERE COALESCE(updated_at, created_at) >= :since
        ORDER BY COALESCE(updated_at, created_at)
    """)
    yield from _read_in_chunks(source_engine, table, query, {"since": since}, chunksize)