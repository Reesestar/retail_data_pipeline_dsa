import pandas as pd
from sqlalchemy import text

from logger import get_logger

log = get_logger("extract")


def extract_table(source_engine, table, chunksize=10_000):
    """Read shop.<table> from the source, yielding one DataFrame of up to `chunksize` rows at a time."""
    query = text(f"SELECT * FROM shop.{table}")
    rows_read = 0
    log.info(f"{table}: reading from source in chunks of {chunksize:,}")
    with source_engine.connect().execution_options(stream_results=True) as conn:
        for number, chunk in enumerate(pd.read_sql(query, conn, chunksize=chunksize), start=1):
            rows_read += len(chunk)
            log.info(f"{table}: read chunk {number} ({len(chunk):,} rows, {rows_read:,} so far)")
            yield chunk
    log.info(f"{table}: finished reading, {rows_read:,} rows in total")