## This scripts helps to retry the extraction if it fails.
import time

from sqlalchemy.exc import OperationalError

from logger import get_logger

log = get_logger("retry")


def with_retries(action, description, attempts=3, wait_seconds=10):
    """Run action(); if the database connection fails, wait and try again, up to `attempts` times."""
    for attempt in range(1, attempts + 1):
        try:
            return action()
        except OperationalError as error:          
            if attempt == attempts:
                log.error(f"{description}: failed after {attempts} attempts, giving up")
                raise
            reason = str(error.orig).strip().splitlines()[0]
            log.warning(f"{description}: connection problem on attempt {attempt}/{attempts} "
                        f"({reason}); retrying in {wait_seconds}s")
            time.sleep(wait_seconds)