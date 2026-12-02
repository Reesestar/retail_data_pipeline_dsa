import logging
import sys

from config import LOG_DIR

LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)-26s | %(message)s"


def _setup_once():
    """Set up the shared 'pipeline' logger: write to the screen and to logs/pipeline.log."""
    base = logging.getLogger("pipeline")
    if base.handlers:                 
        return
    LOG_DIR.mkdir(exist_ok=True)
    base.setLevel(logging.INFO)
    base.propagate = False            
    formatter = logging.Formatter(LOG_FORMAT)

    to_file = logging.FileHandler(LOG_DIR / "pipeline.log", encoding="utf-8")  
    to_file.setFormatter(formatter)
    to_screen = logging.StreamHandler(sys.stdout)
    to_screen.setFormatter(formatter)

    base.addHandler(to_file)
    base.addHandler(to_screen)


def get_logger(name):
    """A logger for one script, e.g. get_logger("test_connection").
    All scripts share logs/pipeline.log; each line shows which script wrote it."""
    _setup_once()
    return logging.getLogger(f"pipeline.{name}")