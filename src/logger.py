"""
logger.py
=========
Sets up logging for the whole app. Every important action (resume parsed,
error occurred, webhook sent, etc.) gets written to TWO places:
1. The console (so you see it live while developing)
2. logs/app.log (so you have a permanent history to look back at)
"""

import logging
import sys

from src import config


def get_logger(name: str = "talentscan") -> logging.Logger:
    logger = logging.getLogger(name)

    # Prevents adding duplicate handlers if get_logger() is called more than once
    if logger.handlers:
        return logger

    logger.setLevel(getattr(logging, config.LOG_LEVEL, logging.INFO))

    fmt = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")

    # Handler 1: print to the terminal
    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(fmt)
    logger.addHandler(console)

    # Handler 2: write to logs/app.log
    file_handler = logging.FileHandler(config.LOGS_DIR / "app.log")
    file_handler.setFormatter(fmt)
    logger.addHandler(file_handler)

    return logger


# Shared logger instance — import this everywhere with: `from src.logger import logger`
logger = get_logger()
