"""
backend/dispatcher.py
Central event and alert routing logic
Python 3.12 compatible
"""

from __future__ import annotations

import logging
from typing import Dict, Any
from threading import Thread

from backend.utils.time_utils import utc_now
from backend.config import ALERT_COOLDOWN_SECONDS
from backend.state import get_state

logger = logging.getLogger("backend.dispatcher")

# -------------------------------------------------
# Internal helpers
# -------------------------------------------------
def _send_notifications(event: Dict[str, Any]) -> None:
    """
    Runs in a background thread to avoid blocking
    """
    try:
        from backend.notifications.email_sender import send_email_alert
    except Exception:
        logger.exception("Email sender import failed")
        send_email_alert = None

    try:
        from backend.notifications.sms_sender import send_sms_alert
    except Exception:
        logger.exception("SMS sender import failed")
        send_sms_alert = None

    if send_email_alert:
        try:
            send_email_alert(event)
        except Exception:
            logger.exception("Email alert failed")

    if send_sms_alert:
        try:
            send_sms_alert(event)
        except Exception:
            logger.exception("SMS alert failed")


# -------------------------------------------------
# Public API
# -------------------------------------------------
def dispatch_event(event_type: str, payload: Dict[str, Any]) -> None:
    """
    Entry point used by video/audio detectors

    event_type: e.g. 'person_detected', 'glass_break'
    payload: structured event data
    """
    if not isinstance(event_type, str) or not event_type:
        logger.warning("Invalid event_type received")
        return

    if not isinstance(payload, dict):
        logger.warning("Invalid payload received")
        return

    state = get_state()
    now = utc_now()

    # -------------------------------------------------
    # Cooldown enforcement
    # -------------------------------------------------
    last_event_time = state.last_alert_times.get(event_type)
    if last_event_time:
        elapsed = (now - last_event_time).total_seconds()
        if elapsed < ALERT_COOLDOWN_SECONDS:
            logger.info(
                "Cooldown active for %s (%.2fs remaining)",
                event_type,
                ALERT_COOLDOWN_SECONDS - elapsed,
            )
            return

    # -------------------------------------------------
    # Update state BEFORE sending alerts
    # -------------------------------------------------
    state.last_alert_times[event_type] = now

    event = {
        "type": event_type,
        "timestamp": now.isoformat(),
        "payload": payload,
    }

    logger.info("Dispatching event: %s", event_type)

    # -------------------------------------------------
    # Fire-and-forget notifications
    # -------------------------------------------------
    Thread(
        target=_send_notifications,
        args=(event,),
        daemon=True,
    ).start()
