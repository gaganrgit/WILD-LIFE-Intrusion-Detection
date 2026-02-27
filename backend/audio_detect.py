"""
backend/audio_detect.py

Real-time audio detection module using:
- sounddevice for microphone capture
- librosa for MFCC feature extraction
- sklearn-compatible model via joblib

Python 3.10–3.12 compatible.
No functionality reduced.
"""

from __future__ import annotations

import logging
import threading
import time
from typing import Optional

logger = logging.getLogger("backend.audio_detect")

# -------------------------------------------------
# Thread control
# -------------------------------------------------
_stop_event = threading.Event()
_thread: Optional[threading.Thread] = None

# -------------------------------------------------
# Configuration
# -------------------------------------------------
DEFAULT_SAMPLE_RATE = 22050
DEFAULT_DURATION = 1.0  # seconds
N_MFCC = 13


# -------------------------------------------------
# Model loading
# -------------------------------------------------
def load_audio_model(model_path: str):
    """
    Load a trained sklearn-compatible audio model.
    """
    try:
        import joblib
    except Exception as exc:
        raise RuntimeError("joblib is required for audio model loading") from exc

    try:
        model = joblib.load(model_path)
        return model
    except Exception as exc:
        raise RuntimeError(f"Failed to load audio model: {model_path}") from exc


# -------------------------------------------------
# Audio detection loop
# -------------------------------------------------
def _audio_detection_loop(
    model_path: str,
    sample_rate: int,
    duration: float,
) -> None:
    # Lazy imports for cross-version stability
    try:
        import numpy as np
        import sounddevice as sd
        import librosa
    except Exception as exc:
        logger.critical("Audio dependencies failed to import: %s", exc)
        return

    from backend.dispatcher import dispatch_event

    # ---- Load model ----
    try:
        model = load_audio_model(model_path)
        logger.info("Audio model loaded successfully")
    except Exception:
        logger.exception("Audio detection aborted: model load failure")
        return

    logger.info(
        "Audio detection started (sample_rate=%d, duration=%.2fs)",
        sample_rate,
        duration,
    )

    while not _stop_event.is_set():
        # -------------------------------------------------
        # 1. Capture audio
        # -------------------------------------------------
        try:
            audio = sd.rec(
                frames=int(sample_rate * duration),
                samplerate=sample_rate,
                channels=1,
                dtype="float32",
                blocking=True,
            )
        except Exception:
            logger.exception("Audio capture failed")
            time.sleep(0.5)
            continue

        # -------------------------------------------------
        # 2. Feature extraction (MFCC)
        # -------------------------------------------------
        try:
            audio = audio.flatten()
            mfcc = librosa.feature.mfcc(
                y=audio,
                sr=sample_rate,
                n_mfcc=N_MFCC,
            )
            features = mfcc.mean(axis=1).reshape(1, -1)
        except Exception:
            logger.exception("MFCC feature extraction failed")
            continue

        # -------------------------------------------------
        # 3. Model inference
        # -------------------------------------------------
        try:
            prediction = model.predict(features)[0]
            confidence = None

            if hasattr(model, "predict_proba"):
                confidence = float(model.predict_proba(features).max())
        except Exception:
            logger.exception("Audio model inference failed")
            continue

        # -------------------------------------------------
        # 4. Dispatch event
        # -------------------------------------------------
        try:
            dispatch_event(
                event_type="audio_detection",
                payload={
                    "label": str(prediction),
                    "confidence": confidence,
                },
            )
        except Exception:
            logger.exception("Failed to dispatch audio detection event")

        # -------------------------------------------------
        # 5. Throttle loop
        # -------------------------------------------------
        time.sleep(0.05)

    logger.info("Audio detection loop exited cleanly")


# -------------------------------------------------
# Public control API
# -------------------------------------------------
def start_audio_detection(
    model_path: str,
    sample_rate: int = DEFAULT_SAMPLE_RATE,
    duration: float = DEFAULT_DURATION,
) -> None:
    global _thread

    if _thread and _thread.is_alive():
        logger.info("Audio detection already running")
        return

    _stop_event.clear()

    _thread = threading.Thread(
        target=_audio_detection_loop,
        args=(model_path, sample_rate, duration),
        daemon=True,
        name="AudioDetectionThread",
    )
    _thread.start()

    logger.info("Audio detection thread started")


def stop_audio_detection() -> None:
    _stop_event.set()

    if _thread:
        _thread.join(timeout=3.0)

    logger.info("Audio detection stopped")
