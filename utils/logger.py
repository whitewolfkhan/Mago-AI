"""
utils/logger.py
===============

Tiny logging helper so every module shares one configured logger.

Usage::

    from utils.logger import get_logger
    log = get_logger(__name__)
    log.info("something happened")
"""

from __future__ import annotations

import logging
import sys
from functools import lru_cache

_LOG_FORMAT = "%(asctime)s | %(levelname)-7s | %(name)s | %(message)s"
_DATE_FORMAT = "%H:%M:%S"


@lru_cache(maxsize=None)
def get_logger(name: str = "mago_ai") -> logging.Logger:
    """Return a process-wide singleton logger configured for stdout.

    Args:
        name: Logger name, typically ``__name__`` of the caller.

    Returns:
        A configured :class:`logging.Logger`.
    """
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter(_LOG_FORMAT, _DATE_FORMAT))
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
        logger.propagate = False
    return logger
