# VoiceIt — Project Overview

A lightweight, browser-based Text-to-Speech tool. Type text or upload a photo of printed text, and hear it read aloud instantly — no accounts, no setup, no cost.

---

## What Does This Project Do?

VoiceIt is a web application with two core features:

1. **Text-to-Speech** — Type or paste text into a textarea, click "Convert to Speech", and the audio plays immediately in the browser. You can also download it as an MP3.

2. **Image-to-Speech (OCR)** — Upload a photo of a printed page (JPG, PNG, or WEBP). The system extracts the text using optical character recognition (OCR), converts it to speech, and plays it back. Useful for turning book pages, signs, or documents into audio.

Everything runs through a simple two-tab interface — no accounts, no configuration, no installation required for end users. Just open the URL and use it.

---

## Technology Stack

### Frontend

| Technology | Version | Role |
|---|---|---|
| React | 19.x | UI framework |
| Vite | 8.x | Build tool and dev server |
| react-dropzone | 15.x | Drag-and-drop image upload |
| Native `<audio>` element | — | In-browser audio playback |
| CSS (custom) | — | Styling (no framework) |

### Backend

| Technology | Version | Role |
|---|---|---|
| Python | 3.11+ | Runtime |
| FastAPI | 0.135.x | HTTP API framework |
| Uvicorn | 0.44.x | ASGI server |
| gTTS | 2.5.x | Text-to-speech via Google's TTS API |
| pyttsx3 | 2.99 | Offline TTS fallback (uses system voices) |
| pytesseract | 0.3.x | OCR via Google Tesseract |
| Pillow | 12.x | Image preprocessing for OCR |
| Pydantic | 2.x | Request validation and settings |
| slowapi | 0.1.9 | Rate limiting (10 requests/min per IP) |

### System Dependencies

| Dependency | Required For |
|---|---|
| Node.js 18+ | Frontend build and dev server |
| Tesseract OCR | Image-to-text feature (not needed for text-only TTS) |

---

## Cost

**This project is entirely free to run.**

| Component | Cost |
|---|---|
| gTTS (Google Text-to-Speech) | Free — no API key needed, no usage limits published |
| Tesseract OCR | Free and open-source |
| pyttsx3 (offline fallback) | Free — uses OS-provided voices |
| All Python/Node packages | Free and open-source |
| Local development | Free |

### Deployment costs (optional)

| Platform | Free Tier | Limitations |
|---|---|---|
| **Vercel** (frontend) | Yes | Generous; suitable for production |
| **Railway** (backend) | Yes | Limited free hours per month; app stops when exhausted |
| **Render** (backend alt) | Yes | Service sleeps after 15 min inactivity; ~30s cold start |
| **Fly.io** (backend alt) | Yes | 3 shared VMs free; does not sleep |

**Bottom line:** You can deploy and run this app for $0/month on free tiers. You only pay if traffic exceeds free-tier limits.

---

## Strengths

- **Zero cost** — Every component in the stack is free and open-source. No API keys, no subscriptions.
- **Simple architecture** — Two services (React SPA + FastAPI), no database, no message queue, no background workers. Easy to understand and maintain.
- **Works on any device** — Responsive design; works on phones, tablets, and desktops via a browser.
- **No user accounts** — No authentication, no data storage, no privacy concerns. Audio is generated in-memory and streamed directly.
- **Graceful degradation** — If gTTS fails (no internet, Google blocks), the backend automatically falls back to pyttsx3 offline voices.
- **Rate-limited** — Built-in protection against abuse (10 requests/minute per IP via slowapi).
- **Fast feedback loop** — Text-to-speech for short inputs typically returns in 1-2 seconds.
- **Accessible** — ARIA attributes, keyboard navigation, screen-reader-friendly status updates.

---

## Limitations

### OCR (Image-to-Text)

- **Clean printed text only** — Tesseract works well on high-contrast, straight, typed text (books, documents, signs). It struggles with:
  - Handwriting (not supported)
  - Skewed, rotated, or curved text
  - Low-resolution or blurry images
  - Multi-column layouts (newspapers, magazines) — word order may be garbled
- **English only** (prototype) — Other languages require additional Tesseract language packs.
- **Max image size** — 10MB per upload.

### TTS (Text-to-Speech)

- **gTTS requires internet** on the server. If the server has no internet access, it falls back to pyttsx3, which sounds robotic.
- **No SSML support** — You cannot control pauses, emphasis, pitch, or speed (except gTTS's `slow` mode).
- **Max text length** — 5,000 characters per request. Longer texts are rejected.
- **No voice selection** — You get one voice per engine. No male/female/accent options.
- **Latency on long text** — Texts with thousands of words may take several seconds to synthesize.

### General

- **No history** — Once you navigate away, the audio is gone. No saved sessions.
- **No real-time streaming** — The full audio file is generated before playback begins. There is no chunk-by-chunk streaming.
- **Audio format** — gTTS produces MP3. pyttsx3 on Linux produces WAV. The app handles both, but the download filename always says `.mp3`.

---

## Considerations

### Security
- **CORS** is set to `*` (allow all origins) in the prototype. Lock it down to your frontend URL before any public deployment.
- **Rate limiting** is in place but basic (IP-based). A determined user behind a VPN/proxy could circumvent it.
- **No input sanitization beyond length** — Text is passed directly to gTTS/pyttsx3. These libraries handle their own escaping, but be aware if swapping engines.

### Reliability
- **gTTS depends on Google** — Google does not officially document or guarantee this free endpoint. It could change, rate-limit, or disappear. The pyttsx3 fallback mitigates this.
- **Free-tier hosting sleeps** — Railway and Render free tiers spin down after inactivity. First request after sleep takes 15-30 seconds.

### Performance
- **No caching** — Every identical request re-synthesizes the audio. Adding a simple in-memory or Redis cache would significantly reduce latency for repeated texts.
- **Synchronous TTS** — The gTTS and pyttsx3 calls block the async event loop. For production use, run them in a thread pool (`asyncio.to_thread` or FastAPI's `BackgroundTasks`).

---

## Breaking Points

These are the scenarios where the app will fail or degrade significantly:

| Scenario | What Happens |
|---|---|
| Server has no internet + `TTS_ENGINE=gtts` | gTTS fails, falls back to pyttsx3 (lower quality but works) |
| Server has no internet + no system TTS voices | Both engines fail; 500 error returned |
| Google blocks the server IP (excessive gTTS calls) | Same as above — falls back to pyttsx3 |
| Tesseract not installed | OCR endpoint returns 500; text-to-speech still works fine |
| User uploads a 10MB+ image | Rejected with 413 error |
| Text longer than 5,000 characters | Rejected with 422 error |
| OCR extracts text longer than 5,000 characters | Rejected with 422 error |
| Many concurrent users (>50 simultaneous) | Uvicorn single-worker will bottleneck on synchronous TTS calls |
| Railway free hours exhausted | Backend goes offline; frontend shows network errors |

---

## Installation

### Prerequisites

- **Node.js** 18+ ([download](https://nodejs.org/))
- **Python** 3.11+ ([download](https://www.python.org/downloads/))
- **Tesseract OCR** (only needed for the image-to-speech feature)
  - Windows: [Download installer](https://github.com/tesseract-ocr/tessdoc) — note the install path
  - macOS: `brew install tesseract`
  - Ubuntu/Debian: `sudo apt-get install tesseract-ocr`

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd RealTIme_TTS
```

### 2. Backend setup

```bash
cd backend

# Create and activate virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create environment file
cp .env.example .env
```

If you're on **Windows** and installed Tesseract, edit `backend\.env` and set:
```
TESSERACT_CMD=C:/Program Files/Tesseract-OCR/tesseract.exe
```

Start the backend:
```bash
uvicorn app.main:app --reload --port 8000
```

Backend runs at: **http://localhost:8000**
API docs at: **http://localhost:8000/docs**

### 3. Frontend setup

Open a **second terminal**:

```bash
cd frontend

# Install dependencies
npm install

# Create environment file
cp .env.example .env

# Start dev server
npm run dev
```

Frontend runs at: **http://localhost:5173**

### 4. Use it

Open **http://localhost:5173** in your browser. Both terminals must remain running.

---

## Project Structure

```
RealTIme_TTS/
├── frontend/                         # React application (Vite)
│   ├── src/
│   │   ├── components/
│   │   │   ├── TextInputPanel.jsx    # Text input + character counter
│   │   │   ├── ImageUploadPanel.jsx  # Drag-and-drop image upload
│   │   │   ├── AudioPlayer.jsx       # Audio playback + download
│   │   │   └── StatusBar.jsx         # Loading / success / error display
│   │   ├── App.jsx                   # Root component + state management
│   │   ├── App.css                   # All styles
│   │   └── api.js                    # API fetch wrappers
│   ├── .env.example
│   └── package.json
│
├── backend/                          # FastAPI application
│   ├── app/
│   │   ├── main.py                   # App setup, CORS, error handling
│   │   ├── config.py                 # Environment settings (Pydantic)
│   │   ├── routers/
│   │   │   └── tts.py                # API endpoints
│   │   └── services/
│   │       ├── tts_service.py        # TTS with gTTS → pyttsx3 fallback
│   │       └── ocr_service.py        # OCR with Tesseract + Pillow
│   ├── tests/
│   │   ├── test_tts.py
│   │   └── test_ocr.py
│   ├── requirements.txt
│   ├── .env.example
│   ├── Procfile                      # Railway deployment
│   └── nixpacks.toml                 # Railway Tesseract install
│
├── tts-project-plan.md               # Detailed technical spec
└── PROJECT_OVERVIEW.md               # This file
```
