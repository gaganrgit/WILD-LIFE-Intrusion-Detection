# Smart Surveillance System

A full-stack **Audio & Video Surveillance System** providing real-time detection, alerting, and monitoring through a modern web-based dashboard.

## Features

- **Video Detection** using YOLO object detection
- **Audio Detection** using MFCC feature extraction + ML model
- **Email Alerts** via SMTP (Gmail and other providers)
- **SMS Alerts** gateway-ready
- **Modern Web UI** with responsive design and dark mode
- **Real-time Monitoring** with live video streaming
- **Comprehensive Logging** system event tracking
- **RESTful API** for easy integration

## Quick Start

### 1. Clone and Setup

```bash
# Navigate to project directory
cd WILD

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file in the project root:

```env
# Alert settings
ALERT_COOLDOWN_SECONDS=30

# Email configuration (optional)
EMAIL_ENABLED=true
EMAIL_SMTP_HOST=smtp.gmail.com
EMAIL_SMTP_PORT=587
EMAIL_USERNAME=your_email@gmail.com
EMAIL_PASSWORD=your_gmail_app_password
EMAIL_TO_ADDRESSES=receiver1@gmail.com,receiver2@gmail.com

# SMS configuration (optional)
SMS_ENABLED=false

# Models (ensure these files exist)
VIDEO_MODEL_PATH=models/video_model.pt
AUDIO_MODEL_PATH=models/audio_model.pkl

# Camera configuration
CAMERA_INDEX=0

# Audio configuration
AUDIO_SAMPLE_RATE=22050
AUDIO_DURATION_SECONDS=1.0
```

> **Note**: Gmail requires an App Password, not your normal account password. Generate one from your Google Account security settings.

### 3. Download Models

Download your trained models and place them in the appropriate directories:

```
models/
├── video_model.pt    # YOLO video detection model
└── audio_model.pkl   # Audio classification model (scikit-learn compatible)
```

### 4. Run the Application

```bash
# Start the FastAPI backend
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Expected output:
```
Application lifespan: startup completed successfully
Uvicorn running on http://127.0.0.1:8000
```

### 5. Access the Web Interface

Open your browser and navigate to:

| Page | URL |
|------|-----|
| Welcome | http://127.0.0.1:8000/ |
| Dashboard | http://127.0.0.1:8000/dashboard.html |
| Alerts | http://127.0.0.1:8000/alerts.html |
| Logs | http://127.0.0.1:8000/logs.html |
| Audio | http://127.0.0.1:8000/audio.html |

## API Endpoints

### Control Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/video` | Start/Stop video detection |
| POST | `/api/audio` | Start/Stop audio detection |
| GET | `/api/status` | Get current system status |

**Request body for start/stop:**
```json
{
  "enable": true
}
```

### Data Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/alerts` | Get recent alerts (limit=100) |
| GET | `/api/logs` | Get recent logs (limit=100) |

### System Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Root endpoint |
| GET | `/health` | Health check |
| GET | `/video/stream` | Live video stream (MJPEG) |

## Project Structure

```
WILD/
├── backend/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── config.py            # Environment configuration
│   ├── events.py            # API routes
│   ├── state.py             # Global state management
│   ├── dispatcher.py        # Event/alert routing
│   ├── video_detect.py      # YOLO video detection
│   ├── audio_detect.py      # Audio ML detection
│   ├── camera.py            # Camera singleton
│   ├── notifications/
│   │   ├── __init__.py
│   │   ├── email_sender.py  # SMTP email alerts
│   │   └── sms_sender.py    # SMS gateway alerts
│   └── utils/
│       ├── __init__.py
│       └── time_utils.py    # Time utilities
│
├── frontend/
│   ├── html/
│   │   ├── welcome.html     # Landing page
│   │   ├── dashboard.html   # Main dashboard
│   │   ├── alerts.html      # Alerts history
│   │   ├── logs.html        # System logs
│   │   └── audio.html       # Audio monitoring
│   ├── css/
│   │   └── styles.css       # Modern responsive styles
│   └── js/
│       ├── dashboard.js     # Dashboard logic
│       ├── alerts.js        # Alerts page logic
│       ├── logs.js          # Logs page logic
│       └── audio.js         # Audio page logic
│
├── models/
│   ├── video_model.pt       # YOLO model (user-provided)
│   └── audio_model.pkl      # Audio model (user-provided)
│
├── requirements.txt         # Python dependencies
├── .env.example            # Environment template
├── .env                    # Environment variables (create this)
├── README.md              # This file
│
└── .vscode/
    ├── settings.json       # VS Code settings
    └── launch.json         # Debug configurations
```

## System Requirements

### Python
- Python 3.10, 3.11, or 3.12

### OS-Level Dependencies

**Windows:**
- PortAudio library
- Microphone permissions
- Webcam drivers installed

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install portaudio19-dev ffmpeg
```

**macOS:**
```bash
brew install portaudio ffmpeg
```

## Using the System

### Starting Detection

1. Open the **Dashboard** page
2. Click **Start Video Detection** to begin camera monitoring
3. Click **Start Audio Detection** to begin audio monitoring
4. Watch the live video stream and status indicators

### Viewing Alerts

1. Navigate to the **Alerts** page
2. View detection events in the table
3. Use the filter dropdown to show specific event types
4. See confidence scores and timestamps

### Monitoring Logs

1. Navigate to the **Logs** page
2. View system events and errors
3. Filter by log level (INFO, WARNING, ERROR)
4. Monitor system health

### Audio Monitoring

1. Navigate to the **Audio** page
2. Start/stop audio detection
3. View last detected event and confidence
4. See real-time audio activity visualization

## VS Code Setup

### Recommended Extensions

Install these extensions for the best development experience:

1. **Python** (ms-python.python)
2. **Pylance** (ms-python.vscode-pylance)
3. **Prettier** (esbenp.prettier-vscode)
4. **AutoDocstring** (njpwerner.autodocstring)
5. **Todo Tree** (gruntfuggly.todo-tree)
6. **Code Spell Checker** (streetsidesoftware.code-spell-checker)

### Debugging

Open the **Run and Debug** panel (Ctrl+Shift+D) and select:

- **Python: FastAPI Application** - Debug the backend
- **Node.js: Frontend** - Serve frontend files
- **Full Stack: FastAPI + Frontend** - Debug both simultaneously

### Terminal Setup

Press `Ctrl+`` to open the integrated terminal, then:

```bash
# Activate virtual environment
.\venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/macOS

# Start the server
uvicorn backend.main:app --reload
```

## Troubleshooting

### Camera Issues

**Problem:** Camera not available
- Check if camera is connected and drivers are installed
- Verify CAMERA_INDEX in .env (try 0, 1, 2...)
- Ensure no other application is using the camera

**Problem:** Video stream shows "Camera Off"
- Start video detection from the dashboard
- Check camera permissions

### Audio Issues

**Problem:** Audio capture fails
- Install PortAudio library
- Check microphone permissions
- Verify AUDIO_SAMPLE_RATE setting

**Problem:** No audio events detected
- Ensure audio model is properly trained
- Check confidence threshold settings

### Model Issues

**Problem:** Model loading fails
- Verify model file paths in .env
- Ensure model files are in correct format
- Check model compatibility (YOLO v8 for video)

### Email Issues

**Problem:** Emails not sending
- Verify EMAIL_ENABLED=true
- Check Gmail App Password is correct
- Ensure SMTP port (587) is not blocked
- Check spam folder

### Frontend Issues

**Problem:** Static files not loading
- Ensure frontend files are in correct locations
- Check browser console for 404 errors
- Restart the server after file changes

## Common Issues

| Issue | Solution |
|-------|----------|
| Module not found | Run `pip install -r requirements.txt` |
| Camera busy | Close other applications using camera |
| Microphone permission | Allow microphone access in OS settings |
| CORS error | Check allow_origins in main.py |
| Model load error | Verify model paths in .env |

## License

For academic, internal, and prototype use. No warranty provided.

## Support

For issues and questions:
1. Check the logs page for error details
2. Verify all dependencies are installed
3. Check the troubleshooting section above
4. Review browser console for frontend errors

---

Built with FastAPI, YOLO, and modern web technologies.
