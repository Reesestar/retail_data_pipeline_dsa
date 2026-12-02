import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent   # the retail-data-pipeline_dsa folder
load_dotenv(PROJECT_ROOT / ".env")


def setting(name, required=True):
    """Read one value from .env, failing clearly if a required one is missing."""
    value = os.getenv(name, "")
    if required and not value:
        raise RuntimeError(f"Missing {name} in .env")
    return value


SOURCE = {
    "host": setting("SOURCE_DB_HOST"),
    "port": int(setting("SOURCE_DB_PORT")),
    "database": setting("SOURCE_DB_NAME"),
    "username": setting("SOURCE_DB_USER"),
    "password": setting("SOURCE_DB_PASSWORD"),
}

WAREHOUSE = {
    "host": setting("WAREHOUSE_DB_HOST"),
    "port": int(setting("WAREHOUSE_DB_PORT")),
    "database": setting("WAREHOUSE_DB_NAME"),
    "username": setting("WAREHOUSE_DB_USER"),
    "password": setting("WAREHOUSE_DB_PASSWORD", required=False),
}

LOG_DIR = PROJECT_ROOT / "logs"