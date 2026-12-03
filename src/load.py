import pandas as pd
from sqlalchemy import MetaData, Table, func, text
from sqlalchemy.dialects.postgresql import insert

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
                method="multi",       
                chunksize=1_000,
            )
            rows_loaded += len(df)
            log.info(f"{table}: wrote {len(df):,} rows to staging ({rows_loaded:,} so far)")
    log.info(f"{table}: committed, staging.{table} now holds {rows_loaded:,} rows")
    return rows_loaded


def _to_records(df):
    """DataFrame -> list of dicts for the database, with pandas' NaN/NaT turned into SQL NULL."""
    return df.astype(object).where(pd.notna(df), None).to_dict("records")


def incremental_load(warehouse_engine, table, primary_key, chunks):
    """Upsert the given chunks into staging.<table>, then move the watermark forward.
    Data and watermark are saved in ONE transaction: both succeed, or neither does."""
    rows_loaded = 0
    newest = None
    with warehouse_engine.begin() as conn:
        target = Table(table, MetaData(), schema="staging", autoload_with=conn)
        for df in chunks:
            if df.empty:
                continue
            insert_rows = insert(target).values(_to_records(df))
            overwrite = {col: insert_rows.excluded[col] for col in df.columns if col != primary_key}
            overwrite["_loaded_at"] = func.now()
            conn.execute(insert_rows.on_conflict_do_update(index_elements=[primary_key], set_=overwrite))
            rows_loaded += len(df)

            chunk_newest = df["updated_at"].fillna(df["created_at"]).max()
            newest = chunk_newest if newest is None else max(newest, chunk_newest)
            log.info(f"{table}: upserted {len(df):,} rows ({rows_loaded:,} so far)")

        if newest is None:
            log.info(f"{table}: no new or changed rows, watermark unchanged")
        else:
            conn.execute(text("""
                INSERT INTO etl.watermarks (table_name, last_updated_at, updated_at)
                VALUES (:table, :newest, NOW())
                ON CONFLICT (table_name)
                DO UPDATE SET last_updated_at = EXCLUDED.last_updated_at, updated_at = NOW()
            """), {"table": table, "newest": newest})
            log.info(f"{table}: committed {rows_loaded:,} rows; watermark moved to {newest}")
    return rows_loaded