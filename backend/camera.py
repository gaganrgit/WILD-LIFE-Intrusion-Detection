"""
backend/camera.py

Camera access and frame capture utilities.
Python 3.10–3.12 compatible.
No functionality reduced.
"""

from __future__ import annotations

import logging
import threading
from typing import Optional

logger = logging.getLogger("backend.camera")

# -------------------------------------------------
# Internal camera registry (prevents double-open)
# -------------------------------------------------
_camera_lock = threading.Lock()
_camera_instance: Optional["cv2.VideoCapture"] = None


def get_camera(camera_index: int = 0):
    """
    Get a singleton OpenCV VideoCapture instance.
    Ensures the camera is opened only once.
    """
    global _camera_instance

    try:
        import cv2
    except Exception as exc:
        logger.critical("OpenCV (cv2) is required for camera access")
        raise RuntimeError("OpenCV not available") from exc

    with _camera_lock:
        if _camera_instance is not None:
            if _camera_instance.isOpened():
                return _camera_instance
            else:
                try:
                    _camera_instance.release()
                except Exception:
                    pass
                _camera_instance = None

        try:
            cap = cv2.VideoCapture(camera_index)
            if not cap.isOpened():
                raise RuntimeError(f"Failed to open camera index {camera_index}")
            _camera_instance = cap
            logger.info("Camera initialized at index %d", camera_index)
            return _camera_instance
        except Exception as exc:
            logger.exception("Camera initialization failed")
            raise RuntimeError("Camera access failed") from exc


def release_camera() -> None:
    """
    Release the global camera instance if it exists.
    """
    global _camera_instance

    with _camera_lock:
        if _camera_instance is not None:
            try:
                _camera_instance.release()
                logger.info("Camera released")
            except Exception:
                logger.exception("Failed to release camera")
            finally:
                _camera_instance = None
