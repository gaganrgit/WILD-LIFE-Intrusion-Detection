"""
backend/utils/time_utils.py

UTC time utilities.
Python 3.10–3.12 compatible.
No functionality reduced.
"""

from __future__ import annotations

from datetime import datetime, timezone


def utc_now() -> datetime:
    """
    Return current UTC time as a timezone-aware datetime.
    """
    return datetime.now(timezone.utc)
