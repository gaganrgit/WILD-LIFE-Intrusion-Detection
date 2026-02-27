"""
backend/main.py

FastAPI application entry point for the Smart Surveillance System.

Design guarantees:
- Python 3.10 & 3.12 compatible
- No reduction of existing functionality
- Defensive startup and shutdown
- No blocking operations on the event loop
- Explicit failure boundaries (fail fast if core wiring breaks)
"""

from __future__ import annotations

import logging
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

# ---------------------------------------------------------
# Logging Configuration (explicit, not implicit)
# ---------------------------------------------------------
LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"

logging.basicConfig(
    level=logging.INFO,
    format=LOG_FORMAT,
    handlers=[logging.StreamHandler(sys.stdout)],
)

logger = logging.getLogger("backend.main")

# ---------------------------------------------------------
# Global references for video streaming
# ---------------------------------------------------------
_video_stream_generator = None

def set_video_generator(generator):
    """Set the video stream generator from video_detect module."""
    global _video_stream_generator
    _video_stream_generator = generator

def get_video_generator():
    """Get the current video stream generator."""
    return _video_stream_generator

# ---------------------------------------------------------
# Lifespan context for startup/shutdown
# ---------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context manager for startup and shutdown."""
    # Startup
    logger.info("Application lifespan: startup initiated")
    
    # Initialize global state
    try:
        from backend.state import initialize_state
        initialize_state()
    except Exception as exc:
        logger.critical(
            "State initialization failed. Startup aborted.",
            exc_info=exc,
        )
        raise
    
    logger.info("Global state initialized")
    
    # Register routers
    try:
        _register_routers(app)
    except Exception:
        logger.critical("Startup aborted due to router failure")
        raise
    
    logger.info("Application lifespan: startup completed successfully")
    
    yield
    
    # Shutdown
    logger.info("Application lifespan: shutdown initiated")
    
    try:
        from backend.state import shutdown_state
        shutdown_state()
    except Exception as exc:
        logger.error(
            "Errors occurred during shutdown cleanup",
            exc_info=exc,
        )
    
    logger.info("Application lifespan: shutdown completed")

# ---------------------------------------------------------
# FastAPI App Initialization
# ---------------------------------------------------------
app = FastAPI(
    title="Smart Surveillance Backend",
    version="1.0.0",
    description="Audio and Video Detection with Alert Dispatching",
    lifespan=lifespan,
)

# ---------------------------------------------------------
# Middleware
# ---------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------
# Router Registration (isolated & validated)
# ---------------------------------------------------------
def _register_routers(application: FastAPI) -> None:
    """
    Register all API routers.
    Failure here is fatal because the API becomes unusable.
    """
    try:
        from backend.events import router as events_router
    except Exception as exc:
        logger.critical("Failed to import events router", exc_info=exc)
        raise RuntimeError("Router import failure") from exc

    try:
        application.include_router(events_router)
    except Exception as exc:
        logger.critical("Failed to include events router", exc_info=exc)
        raise RuntimeError("Router registration failure") from exc

    logger.info("API routers registered successfully")


# ---------------------------------------------------------
# Static File Serving Setup
# ---------------------------------------------------------
def _setup_static_files(application: FastAPI) -> None:
    """Configure static file serving for the frontend."""
    try:
        # Get the directory containing this file
        backend_dir = Path(__file__).parent.parent
        frontend_dir = backend_dir / "frontend"
        
        if frontend_dir.exists():
            # Mount CSS files
            css_dir = frontend_dir / "css"
            if css_dir.exists():
                application.mount("/css", StaticFiles(directory=str(css_dir)), name="css")
            
            # Mount JS files
            js_dir = frontend_dir / "js"
            if js_dir.exists():
                application.mount("/js", StaticFiles(directory=str(js_dir)), name="js")
            
            # Mount HTML files
            html_dir = frontend_dir / "html"
            if html_dir.exists():
                application.mount("/html", StaticFiles(directory=str(html_dir)), name="html")
            
            logger.info("Static file serving configured for frontend")
        else:
            logger.warning("Frontend directory not found, static serving skipped")
    except Exception as exc:
        logger.warning(f"Failed to configure static files: {exc}")


# Configure static files after app creation
_setup_static_files(app)


# ---------------------------------------------------------
# Video Streaming Endpoint
# ---------------------------------------------------------
@app.get("/video/stream", tags=["Video"])
async def video_stream():
    """
    Video stream endpoint for live camera feed.
    Returns MJPEG stream from the active camera.
    """
    import cv2
    import numpy as np
    
    def generate_frames():
        """Generate frames for video streaming."""
        from backend.camera import get_camera
        from backend.state import is_video_running
        
        camera = None
        try:
            if not is_video_running():
                # Return placeholder frame
                frame = np.zeros((480, 640, 3), dtype=np.uint8)
                cv2.putText(frame, "Camera Off", (180, 240), 
                           cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 3)
                _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
                yield b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n'
                return
            
            camera = get_camera()
            
            while True:
                try:
                    ret, frame = camera.read()
                    if not ret or frame is None:
                        break
                    
                    # Encode frame as JPEG
                    _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
                    frame_bytes = buffer.tobytes()
                    
                    # Yield frame with boundary
                    yield (b'--frame\r\n'
                           b'Content-Type: image/jpeg\r\n'
                           b'Content-Length: ' + str(len(frame_bytes)).encode() + b'\r\n'
                           b'\r\n' + frame_bytes + b'\r\n')
                           
                except Exception:
                    break
                    
        except Exception:
            pass
        finally:
            if camera:
                try:
                    # Don't release camera here as it may still be in use
                    pass
                except Exception:
                    pass
    
    return StreamingResponse(
        generate_frames(),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )


# ---------------------------------------------------------
# Root & Health Endpoints (non-negotiable for ops)
# ---------------------------------------------------------
@app.get("/", tags=["System"])
async def root() -> dict:
    """
    Root endpoint for quick sanity checks.
    """
    return {
        "service": "Smart Surveillance Backend",
        "status": "running",
    }


@app.get("/health", tags=["System"])
async def health_check() -> dict:
    """
    Health endpoint for monitoring / orchestration tools.
    """
    return {
        "healthy": True,
    }
