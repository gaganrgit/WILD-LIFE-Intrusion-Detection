"""
backend/video_detect.py

YOLO-based real-time video detection module.
Python 3.10–3.12 compatible.
No functionality reduced.
"""

from __future__ import annotations

import logging
import threading
import time
from typing import Optional

logger = logging.getLogger("backend.video_detect")

# -------------------------------------------------
# Thread control
# -------------------------------------------------
_stop_event = threading.Event()
_thread: Optional[threading.Thread] = None

# -------------------------------------------------
# Configuration
# -------------------------------------------------
DEFAULT_CAMERA_INDEX = 0
FRAME_THROTTLE_SECONDS = 0.05


# -------------------------------------------------
# Model loading
# -------------------------------------------------
def load_video_model(model_path: str):
    """
    Load YOLO / object detection model.
    """
    try:
        from ultralytics import YOLO
    except Exception as exc:
        raise RuntimeError("ultralytics YOLO is required") from exc

    try:
        return YOLO(model_path)
    except Exception as exc:
        raise RuntimeError(f"Failed to load video model: {model_path}") from exc


# -------------------------------------------------
# Detection loop
# -------------------------------------------------
def _video_detection_loop(
    model_path: str,
    camera_index: int,
) -> None:
    try:
        import cv2
        import numpy as np
    except Exception as exc:
        logger.critical("Video dependencies failed to import: %s", exc)
        return

    from backend.dispatcher import dispatch_event
    from backend.camera import get_camera

    # ---- Load model ----
    try:
        model = load_video_model(model_path)
        logger.info("Video model loaded successfully")
    except Exception:
        logger.exception("Video detection aborted: model load failure")
        return

    # ---- Initialize camera ----
    cap = None
    try:
        cap = get_camera(camera_index)
        if cap is None or not cap.isOpened():
            raise RuntimeError("Camera not available")
    except Exception:
        logger.exception("Camera initialization failed")
        return

    logger.info("Video detection started on camera %d", camera_index)

    try:
        while not _stop_event.is_set():
            ret, frame = cap.read()
            if not ret or frame is None:
                logger.warning("Failed to read frame from camera")
                time.sleep(0.1)
                continue

            # -------------------------------------------------
            # Model inference
            # -------------------------------------------------
            try:
                results = model(frame, verbose=False)
            except Exception:
                logger.exception("Video model inference failed")
                continue

            # -------------------------------------------------
            # Parse detections
            # -------------------------------------------------
            try:
                for result in results:
                    if not hasattr(result, "boxes") or result.boxes is None:
                        continue

                    for box in result.boxes:
                        cls_id = int(box.cls[0])
                        confidence = float(box.conf[0])
                        label = model.names.get(cls_id, str(cls_id))

                        dispatch_event(
                            event_type="video_detection",
                            payload={
                                "label": label,
                                "confidence": confidence,
                            },
                        )
            except Exception:
                logger.exception("Detection parsing failed")

            time.sleep(FRAME_THROTTLE_SECONDS)

    except Exception:
        logger.exception("Fatal error in video detection loop")

    finally:
        try:
            if cap:
                cap.release()
        except Exception:
            logger.warning("Failed to release camera resource")

        logger.info("Video detection loop exited cleanly")


# -------------------------------------------------
# Public control API
# -------------------------------------------------
def start_video_detection(
    model_path: str,
    camera_index: int = DEFAULT_CAMERA_INDEX,
) -> None:
    global _thread

    if _thread and _thread.is_alive():
        logger.info("Video detection already running")
        return

    _stop_event.clear()

    _thread = threading.Thread(
        target=_video_detection_loop,
        args=(model_path, camera_index),
        daemon=True,
        name="VideoDetectionThread",
    )
    _thread.start()

    logger.info("Video detection thread started")


def stop_video_detection() -> None:
    _stop_event.set()

    if _thread:
        _thread.join(timeout=3.0)

    logger.info("Video detection stopped")
