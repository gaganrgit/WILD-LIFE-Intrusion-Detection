"""
backend/events.py

API routes for controlling audio/video detection
and querying system status.

Python 3.10–3.12 compatible.
No functionality reduced.
"""

from __future__ import annotations

import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

logger = logging.getLogger("backend.events")

router = APIRouter(prefix="/api", tags=["Events"])


# -------------------------------------------------
# Request models
# -------------------------------------------------
class DetectionControlRequest(BaseModel):
    enable: bool = Field(..., description="Enable or disable detection")


# -------------------------------------------------
# Video control
# -------------------------------------------------
@router.post("/video")
def control_video_detection(req: DetectionControlRequest) -> dict:
    try:
        from backend.state import (
            start_video,
            stop_video,
            is_video_running,
        )

        if req.enable:
            if is_video_running():
                return {"status": "already_running"}
            start_video()
            return {"status": "started"}

        else:
            if not is_video_running():
                return {"status": "already_stopped"}
            stop_video()
            return {"status": "stopped"}

    except Exception as exc:
        logger.exception("Video detection control failed")
        raise HTTPException(
            status_code=500,
            detail="Video detection control failed",
        ) from exc


# -------------------------------------------------
# Audio control
# -------------------------------------------------
@router.post("/audio")
def control_audio_detection(req: DetectionControlRequest) -> dict:
    try:
        from backend.state import (
            start_audio,
            stop_audio,
            is_audio_running,
        )

        if req.enable:
            if is_audio_running():
                return {"status": "already_running"}
            start_audio()
            return {"status": "started"}

        else:
            if not is_audio_running():
                return {"status": "already_stopped"}
            stop_audio()
            return {"status": "stopped"}

    except Exception as exc:
        logger.exception("Audio detection control failed")
        raise HTTPException(
            status_code=500,
            detail="Audio detection control failed",
        ) from exc


# -------------------------------------------------
# Alerts storage (in-memory for demo)
# -------------------------------------------------
_alerts: list[dict] = []


def _add_alert(event_type: str, payload: dict) -> dict:
    """Add a new alert to the storage."""
    from backend.utils.time_utils import utc_now

    alert = {
        "id": len(_alerts) + 1,
        "type": event_type,
        "timestamp": utc_now().isoformat(),
        "payload": payload,
    }
    _alerts.insert(0, alert)  # Most recent first
    # Keep only last 1000 alerts
    if len(_alerts) > 1000:
        _alerts.pop()
    return alert


def get_alerts(limit: int = 100) -> list[dict]:
    """Get recent alerts."""
    return _alerts[:limit]


# -------------------------------------------------
# Logs storage (in-memory for demo)
# -------------------------------------------------
_logs: list[dict] = []


def _add_log(level: str, source: str, message: str) -> None:
    """Add a new log entry."""
    from backend.utils.time_utils import utc_now

    log = {
        "id": len(_logs) + 1,
        "timestamp": utc_now().isoformat(),
        "level": level,
        "source": source,
        "message": message,
    }
    _logs.insert(0, log)  # Most recent first
    # Keep only last 1000 logs
    if len(_logs) > 1000:
        _logs.pop()


def get_logs(limit: int = 100) -> list[dict]:
    """Get recent logs."""
    return _logs[:limit]


# -------------------------------------------------
# Alerts endpoint
# -------------------------------------------------
@router.get("/alerts", tags=["Alerts"])
def get_alerts_endpoint(limit: int = 100) -> list[dict]:
    """
    Get recent alerts from the detection system.
    Returns up to 'limit' most recent alerts, ordered by timestamp (newest first).
    """
    try:
        alerts = get_alerts(limit)
        return alerts
    except Exception as exc:
        logger.exception("Alerts retrieval failed")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve alerts",
        ) from exc


# -------------------------------------------------
# Logs endpoint
# -------------------------------------------------
@router.get("/logs", tags=["Logs"])
def get_logs_endpoint(limit: int = 100) -> list[dict]:
    """
    Get recent system logs.
    Returns up to 'limit' most recent log entries, ordered by timestamp (newest first).
    """
    try:
        logs = get_logs(limit)
        return logs
    except Exception as exc:
        logger.exception("Logs retrieval failed")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve logs",
        ) from exc


# -------------------------------------------------
# System status
# -------------------------------------------------
@router.get("/status")
def system_status() -> dict:
    try:
        from backend.state import (
            is_video_running,
            is_audio_running,
        )

        return {
            "video": is_video_running(),
            "audio": is_audio_running(),
        }

    except Exception as exc:
        logger.exception("System status retrieval failed")
        raise HTTPException(
            status_code=500,
            detail="System status unavailable",
        ) from exc


# -------------------------------------------------
# Export functions for dispatcher
# -------------------------------------------------
def get_alert_function():
    """Return the alert function for the dispatcher to use."""
    return _add_alert


def get_log_function():
    """Return the log function for the dispatcher to use."""
    return _add_log
