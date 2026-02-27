"""
backend/config.py

Global configuration for the Smart Surveillance System.
Python 3.10–3.12 compatible.
No functionality reduced.
"""

from __future__ import annotations

import os
import logging

logger = logging.getLogger("backend.config")

# -------------------------------------------------
# Environment helper
# -------------------------------------------------
def _get_env(
    key: str,
    default=None,
    cast_type=None,
):
    value = os.getenv(key, default)
    if cast_type and value is not None:
        try:
            return cast_type(value)
        except Exception:
            logger.warning(
                "Invalid value for env var %s=%r, using default %r",
                key,
                value,
                default,
            )
            return default
    return value


# -------------------------------------------------
# Alert configuration
# -------------------------------------------------
ALERT_COOLDOWN_SECONDS: int = _get_env(
    "ALERT_COOLDOWN_SECONDS",
    default=30,
    cast_type=int,
)

# -------------------------------------------------
# Email (SMTP) configuration
# -------------------------------------------------
EMAIL_ENABLED: bool = _get_env(
    "EMAIL_ENABLED",
    default="true",
    cast_type=lambda v: str(v).lower() == "true",
)

EMAIL_SMTP_HOST: str = _get_env(
    "EMAIL_SMTP_HOST",
    default="smtp.gmail.com",
)

EMAIL_SMTP_PORT: int = _get_env(
    "EMAIL_SMTP_PORT",
    default=587,
    cast_type=int,
)

EMAIL_USERNAME: str | None = _get_env(
    "EMAIL_USERNAME",
    default=None,
)

EMAIL_PASSWORD: str | None = _get_env(
    "EMAIL_PASSWORD",
    default=None,
)

EMAIL_FROM_ADDRESS: str | None = _get_env(
    "EMAIL_FROM_ADDRESS",
    default=EMAIL_USERNAME,
)

EMAIL_TO_ADDRESSES: list[str] = [
    addr.strip()
    for addr in _get_env(
        "EMAIL_TO_ADDRESSES",
        default="",
    ).split(",")
    if addr.strip()
]

# -------------------------------------------------
# SMS configuration (future gateway ready)
# -------------------------------------------------
SMS_ENABLED: bool = _get_env(
    "SMS_ENABLED",
    default="false",
    cast_type=lambda v: str(v).lower() == "true",
)

SMS_SENDER_ID: str | None = _get_env(
    "SMS_SENDER_ID",
    default=None,
)

SMS_API_KEY: str | None = _get_env(
    "SMS_API_KEY",
    default=None,
)

SMS_API_SECRET: str | None = _get_env(
    "SMS_API_SECRET",
    default=None,
)

# -------------------------------------------------
# Model paths
# -------------------------------------------------
VIDEO_MODEL_PATH: str = _get_env(
    "VIDEO_MODEL_PATH",
    default="models/video_model.pt",
)

AUDIO_MODEL_PATH: str = _get_env(
    "AUDIO_MODEL_PATH",
    default="models/audio_model.pkl",
)

# -------------------------------------------------
# Camera configuration
# -------------------------------------------------
CAMERA_INDEX: int = _get_env(
    "CAMERA_INDEX",
    default=0,
    cast_type=int,
)

# -------------------------------------------------
# Audio configuration
# -------------------------------------------------
AUDIO_SAMPLE_RATE: int = _get_env(
    "AUDIO_SAMPLE_RATE",
    default=22050,
    cast_type=int,
)

AUDIO_DURATION_SECONDS: float = _get_env(
    "AUDIO_DURATION_SECONDS",
    default=1.0,
    cast_type=float,
)

# -------------------------------------------------
# Sanity logging (non-sensitive only)
# -------------------------------------------------
logger.info(
    "Config loaded | cooldown=%ds | email=%s | sms=%s | camera=%d",
    ALERT_COOLDOWN_SECONDS,
    EMAIL_ENABLED,
    SMS_ENABLED,
    CAMERA_INDEX,
)
