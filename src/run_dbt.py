"""Run a dbt command from Python and copy everything dbt prints into logs/pipeline.log.

Usage:  python src/run_dbt.py build 
"""
import os
import subprocess
import sys

from config import PROJECT_ROOT
from logger import get_logger

log = get_logger("dbt")
DBT_DIR = PROJECT_ROOT / "dbt_project"


def run_dbt(args):
    command = ["dbt", *args]
    log.info(f"=== Running: {' '.join(command)} ===")
    no_colours = {**os.environ, "DBT_USE_COLORS": "false"}      
    result = subprocess.run(command, cwd=DBT_DIR, capture_output=True, text=True, env=no_colours)
    for line in result.stdout.splitlines():
        if line.strip():
            log.info(line)
    for line in result.stderr.splitlines():
        if line.strip():
            log.error(line)
    if result.returncode == 0:
        log.info(f"=== dbt {args[0]} finished successfully ===")
    else:
        log.error(f"=== dbt {args[0]} FAILED (exit code {result.returncode}) ===")
    return result.returncode


if __name__ == "__main__":
    arguments = sys.argv[1:] or ["build"]
    if len(arguments) == 1 and " " in arguments[0]:
        arguments = arguments[0].split()
    sys.exit(run_dbt(arguments))