import logging
import os
from logging.handlers import RotatingFileHandler
from typing import Optional

DEFAULT_FORMAT = '%(asctime)s - %(levelname)s - %(message)s'


def _get_level(level: Optional[str | int] = None) -> int:
    """Convert a level name or int to a ``logging`` level."""
    if level is None:
        level = os.getenv('LOGGING_LEVEL', 'INFO')
    if isinstance(level, str):
        return getattr(logging, level.upper(), logging.INFO)
    return int(level)


def get_logger(name: str,
               log_file: Optional[str] = None,
               level: Optional[str | int] = None) -> logging.Logger:
    """Return a configured logger.

    If ``log_file`` is provided, logs are also written to that file using a
    rotating file handler. Multiple calls with the same ``name`` will return
    the same logger instance without adding duplicate handlers.
    """
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    log_level = _get_level(level)
    logger.setLevel(log_level)

    formatter = logging.Formatter(DEFAULT_FORMAT)

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)

    if log_file:
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        file_handler = RotatingFileHandler(log_file, maxBytes=5_000_000, backupCount=3)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


# Provide a module level logger for convenience
logger = get_logger(__name__)
