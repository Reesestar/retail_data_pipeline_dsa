from sqlalchemy import create_engine
from sqlalchemy.engine import URL

from config import SOURCE, WAREHOUSE


def get_source_engine():
    """Read-only connection to the shop database on Supabase."""
    url = URL.create("postgresql+psycopg2", **SOURCE)
    return create_engine(
        url,
        connect_args={"sslmode": "require"}, 
        pool_pre_ping=True,                    
    )


def get_warehouse_engine():
    """Connection to the local retail_dw warehouse."""
    url = URL.create("postgresql+psycopg2", **WAREHOUSE)
    return create_engine(url, pool_pre_ping=True)