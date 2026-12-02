"""Create the retail_dw database (if missing) and run sql/warehouse_ddl.sql on it. Safe to re-run."""
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from config import PROJECT_ROOT, WAREHOUSE
from db import get_warehouse_engine
from logger import get_logger

log = get_logger("setup_warehouse")
DDL_FILE = PROJECT_ROOT / "sql" / "warehouse_ddl.sql"


def create_database_if_missing():
    """Connect to Postgres's built-in 'postgres' database and create retail_dw if it doesn't exist."""
    db_name = WAREHOUSE["database"]
    admin_url = URL.create("postgresql+psycopg2", **{**WAREHOUSE, "database": "postgres"})
    engine = create_engine(admin_url, isolation_level="AUTOCOMMIT")   
    try:
        with engine.connect() as conn:
            exists = conn.execute(
                text("SELECT 1 FROM pg_database WHERE datname = :name"), {"name": db_name}
            ).scalar()
            if exists:
                log.info(f"Database {db_name} already exists, nothing to do")
            else:
                conn.execute(text(f'CREATE DATABASE "{db_name}"'))
                log.info(f"Created database {db_name}")
    finally:
        engine.dispose()


def run_ddl_file():
    """Run every statement in sql/warehouse_ddl.sql, logging each one."""
    sql = DDL_FILE.read_text(encoding="utf-8")
    statements = [s.strip() for s in sql.split(";") if s.strip()]
    if not statements:
        log.warning(f"{DDL_FILE.name} is empty, no tables created yet (fill it on Day 2)")
        return
    engine = get_warehouse_engine()
    try:
        with engine.begin() as conn:                         
            for statement in statements:
                conn.execute(text(statement))
                first_line = next(line for line in statement.splitlines() if not line.startswith("--"))
                log.info(f"Ran: {first_line.strip()}")
        log.info(f"Ran {len(statements)} statements from {DDL_FILE.name}")
    finally:
        engine.dispose()


def main():
    log.info("=== Warehouse setup started ===")
    try:
        create_database_if_missing()
        run_ddl_file()
        log.info("=== Warehouse setup finished ===")
    except Exception:
        log.exception("=== Warehouse setup FAILED ===")
        raise


if __name__ == "__main__":
    main()