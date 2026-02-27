"""
backend/state.py

Centralized runtime state management for audio and video detection.
Python 3.10–3.12 compatible.
No functionality reduced.
"""

from __future__ import annotations

import logging
from typing import Dict

logger = logging.getLogger("backend.state")


class DetectionState:
    """
    Holds global runtime state for detection services.
    """

    def __init__(self) -> None:
        self.video_running: bool = False
        self.audio_running: bool = False
        self.last_alert_times: Dict[str, object] = {}


_state: DetectionState | None = None


# -------------------------------------------------
# State lifecycle
# -------------------------------------------------
def initialize_state() -> None:
    global _state
    if _state is None:
        _state = DetectionState()
        logger.info("Detection state initialized")


def shutdown_state() -> None:
    global _state
    if _state is None:
        return

    try:
        if _state.video_running:
            stop_video()
        if _state.audio_running:
            stop_audio()
    except Exception:
        logger.exception("Error during detection shutdown")

    _state = None
    logger.info("Detection state cleared")


def get_state() -> DetectionState:
    if _state is None:
        raise RuntimeError("State not initialized")
    return _state


# -------------------------------------------------
# Video control
# -------------------------------------------------
def start_video() -> None:
    state = get_state()
    if state.video_running:
        return

    from backend.video_detect import start_video_detection

    start_video_detection(
        model_path="models/video_model.pt",
        camera_index=0,
    )
    state.video_running = True
    logger.info("Video detection started")


def stop_video() -> None:
    state = get_state()
    if not state.video_running:
        return

    from backend.video_detect import stop_video_detection

    stop_video_detection()
    state.video_running = False
    logger.info("Video detection stopped")


def is_video_running() -> bool:
    return get_state().video_running


# -------------------------------------------------
# Audio control
# -------------------------------------------------
def start_audio() -> None:
    state = get_state()
    if state.audio_running:
        return

    from backend.audio_detect import start_audio_detection

    start_audio_detection(
        model_path="models/audio_model.pkl",
    )
    state.audio_running = True
    logger.info("Audio detection started")


def stop_audio() -> None:
    state = get_state()
    if not state.audio_running:
        return

    from backend.audio_detect import stop_audio_detection

    stop_audio_detection()
    state.audio_running = False
    logger.info("Audio detection stopped")


def is_audio_running() -> bool:
    return get_state().audio_running
