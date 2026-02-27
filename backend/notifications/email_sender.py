"""
backend/notifications/email_sender.py

SMTP email alert sender using Gmail App Passwords.
Python 3.10–3.12 compatible.
No functionality reduced.
"""

from __future__ import annotations

import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Any

from backend.config import (
    EMAIL_ENABLED,
    EMAIL_SMTP_HOST,
    EMAIL_SMTP_PORT,
    EMAIL_USERNAME,
    EMAIL_PASSWORD,
    EMAIL_FROM_ADDRESS,
    EMAIL_TO_ADDRESSES,
)

logger = logging.getLogger("backend.notifications.email_sender")


def send_email_alert(event: Dict[str, Any]) -> None:
    if not EMAIL_ENABLED:
        logger.info("Email alerts disabled")
        return

    if not EMAIL_USERNAME or not EMAIL_PASSWORD:
        raise RuntimeError("Email credentials not configured")

    if not EMAIL_TO_ADDRESSES:
        raise RuntimeError("No email recipients configured")

    subject = f"[ALERT] {event.get('type', 'Unknown Event')}"
    body = (
        f"Event Type: {event.get('type')}\n"
        f"Timestamp: {event.get('timestamp')}\n\n"
        f"Payload:\n{event.get('payload')}"
    )

    msg = MIMEMultipart()
    msg["From"] = EMAIL_FROM_ADDRESS or EMAIL_USERNAME
    msg["To"] = ", ".join(EMAIL_TO_ADDRESSES)
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP(EMAIL_SMTP_HOST, EMAIL_SMTP_PORT, timeout=15) as server:
            server.starttls()
            server.login(EMAIL_USERNAME, EMAIL_PASSWORD)
            server.sendmail(
                msg["From"],
                EMAIL_TO_ADDRESSES,
                msg.as_string(),
            )
        logger.info("Email alert sent successfully")
    except Exception as exc:
        logger.exception("Failed to send email alert")
        raise RuntimeError("Email alert failed") from exc
