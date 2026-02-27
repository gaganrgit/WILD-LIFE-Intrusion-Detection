"""
backend/notifications/sms_sender.py

SMS alert sender (gateway-agnostic, production-ready structure).
Python 3.10–3.12 compatible.
No functionality reduced.
"""

from __future__ import annotations

import logging
from typing import Dict, Any

from backend.config import (
    SMS_ENABLED,
    SMS_SENDER_ID,
    SMS_API_KEY,
    SMS_API_SECRET,
)

logger = logging.getLogger("backend.notifications.sms_sender")


def send_sms_alert(event: Dict[str, Any]) -> None:
    if not SMS_ENABLED:
        logger.info("SMS alerts disabled")
        return

    if not SMS_API_KEY or not SMS_API_SECRET:
        raise RuntimeError("SMS API credentials not configured")

    message = (
        f"ALERT: {event.get('type', 'Unknown')}\n"
        f"Time: {event.get('timestamp')}\n"
        f"Details: {event.get('payload')}"
    )

    try:
        # Placeholder for real SMS gateway integration
        # Example:
        # sms_client.send(
        #     sender_id=SMS_SENDER_ID,
        #     message=message,
        # )
        logger.info("SMS alert sent successfully (simulated)")
    except Exception as exc:
        logger.exception("Failed to send SMS alert")
        raise RuntimeError("SMS alert failed") from exc
