## This scripts helps save the run records of a load for easy tracking

from sqlalchemy import text


def record_run(warehouse_engine, run_id, table, load_mode, started_at, rows_loaded, status, error_message=None):
    """Write one row to etl.pipeline_run_log: what ran, when, how many rows, and whether it worked."""
    with warehouse_engine.begin() as conn:
        conn.execute(text("""
            INSERT INTO etl.pipeline_run_log
                (run_id, table_name, load_mode, started_at, rows_loaded, status, error_message)
            VALUES (:run_id, :table, :mode, :started_at, :rows, :status, :error)
        """), {"run_id": run_id, "table": table, "mode": load_mode, "started_at": started_at,
               "rows": rows_loaded, "status": status, "error": error_message})


def read_watermark(warehouse_engine, table):
    """The last updated_at successfully loaded for this table, or None if it has never been loaded."""
    with warehouse_engine.connect() as conn:
        return conn.execute(
            text("SELECT last_updated_at FROM etl.watermarks WHERE table_name = :table"), {"table": table}
        ).scalar()