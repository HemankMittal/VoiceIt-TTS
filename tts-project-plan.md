# Text-to-Speech (TTS) Web App — Technical Project Plan

> **Project codename:** VoiceIt (placeholder)
> **Type:** Prototype / Personal Tool
> **Stack:** React (frontend) + Python/FastAPI (backend)
> **Goal:** Accept text or an image of text, convert it to speech, and let the user play it instantly in the browser — with an optional download.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Goals & Non-Goals](#2-goals--non-goals)
3. [System Architecture](#3-system-architecture)
4. [Component Breakdown](#4-component-breakdown)
   - 4.1 [Frontend (React)](#41-frontend-react)
   - 4.2 [Backend (FastAPI)](#42-backend-fastapi)
   - 4.3 [OCR Engine](#43-ocr-engine)
   - 4.4 [TTS Engine](#44-tts-engine)
5. [API Contract](#5-api-contract)
6. [Data Flow Diagrams](#6-data-flow-diagrams)
   - 6.1 [Text Input Flow](#61-text-input-flow)
   - 6.2 [Image Input Flow](#62-image-input-flow)
7. [Technology Stack](#7-technology-stack)
8. [Directory Structure](#8-directory-structure)
9. [Environment & Configuration](#9-environment--configuration)
10. [Build & Run Instructions](#10-build--run-instructions)
11. [Deployment Guide](#11-deployment-guide)
12. [Error Handling Strategy](#12-error-handling-strategy)
13. [Limitations & Known Constraints](#13-limitations--known-constraints)
14. [Future Improvements (Post-Prototype)](#14-future-improvements-post-prototype)
15. [Dependency Reference](#15-dependency-reference)
16. [Implementation Checklist](#16-implementation-checklist)

---

## 1. Project Overview

The project is a lightweight, browser-based Text-to-Speech tool. A user can either type text directly or upload a photograph / scan of a printed page. The system extracts the text (via OCR when needed) and converts it to an audio file, which plays immediately in the browser without saving any files to the user's device. An optional download button lets the user save the audio if desired.

The application is designed to be:
- **Accessible from any device** with a browser (phone, tablet, laptop)
- **Self-hostable** with free-tier cloud deployment options
- **Simple to operate** — no accounts, no configuration needed by the end user

---

## 2. Goals & Non-Goals

### Goals

- Accept plain text input and convert it to audible speech
- Accept an image (JPG, PNG, WEBP) containing printed text, extract the text via OCR, and convert it to speech
- Stream/return the audio to the browser so it plays immediately (no intermediate file saved to disk on the server or client)
- Allow the user to download the generated audio file if desired
- Work from any device via a deployed URL
- Keep the entire stack free and open-source

### Non-Goals

- Human-like or high-quality voice synthesis (natural-sounding TTS is out of scope for the prototype)
- User accounts, authentication, or history
- Real-time streaming of audio (chunk-by-chunk as it's synthesized) — full audio returned as a blob is sufficient
- Support for handwritten text recognition
- Multi-language OCR (English-first for prototype)
- Mobile app (native iOS/Android)

---

## 3. System Architecture

```
┌───────────────────────────────────────────────────────────────┐
│                        User's Browser                          │
│                                                               │
│   ┌──────────────────────────────────────────────────────┐   │
│   │                  React Frontend                       │   │
│   │                                                       │   │
│   │  ┌────────────┐  ┌──────────────┐  ┌─────────────┐  │   │
│   │  │ Text Input │  │ Image Upload │  │ Audio Player │  │   │
│   │  │  textarea  │  │  Drag & Drop │  │  + Download  │  │   │
│   │  └────────────┘  └──────────────┘  └─────────────┘  │   │
│   └──────────────────────┬───────────────────────────────┘   │
│                           │  HTTP POST (JSON or multipart)    │
└───────────────────────────┼───────────────────────────────────┘
                            │
                            ▼
┌───────────────────────────────────────────────────────────────┐
│                   FastAPI Backend (Python)                      │
│                                                               │
│   POST /api/synthesize  ◄── text (string)                    │
│   POST /api/ocr-and-synthesize  ◄── image file               │
│                                                               │
│   ┌───────────────────┐        ┌──────────────────────────┐  │
│   │    OCR Module     │        │       TTS Module          │  │
│   │                   │        │                           │  │
│   │  pytesseract /    │──text─►│  pyttsx3 / gTTS / Coqui  │  │
│   │  EasyOCR          │        │                           │  │
│   └───────────────────┘        └────────────┬─────────────┘  │
│                                              │                │
│                                    audio bytes (MP3/WAV)      │
└──────────────────────────────────────────────┼────────────────┘
                                               │
                            StreamingResponse / Blob
                                               │
                                               ▼
                                    Browser plays audio
                                    (optional: download)
```

### Key design decisions

| Decision | Choice | Reason |
|---|---|---|
| Audio delivery method | Return full audio blob, not chunked stream | Simpler to implement; adequate for prototype lengths |
| Audio storage | In-memory only (`io.BytesIO`) | No disk I/O, no cleanup needed |
| Frontend audio playback | Native `<audio>` element + Blob URL | No dependencies; works in every modern browser |
| Image-to-text | Tesseract (pytesseract) | Free, offline, well-documented Python bindings |
| TTS engine (default) | gTTS | Zero setup, free, understandable quality |
| TTS engine (offline fallback) | pyttsx3 | No internet dependency; useful for local dev |
| CORS | Enabled globally in FastAPI for prototype | Frontend and backend are on different origins |

---

## 4. Component Breakdown

### 4.1 Frontend (React)

#### Responsibilities
- Render the UI (text input area + image upload zone)
- Send data to the backend API via `fetch`
- Receive the audio blob response and create a local object URL
- Attach the URL to an `<audio>` element and auto-play
- Show a download link using the same blob URL
- Display loading states and error messages

#### Pages / Views

Since this is a single-feature tool, there is only one view — the main app page. No router is required.

#### Key Components

**`App.jsx`** — Root component; holds all state and orchestration logic.

**`TextInputPanel`** — A `<textarea>` for direct text input. Has a character counter and a "Convert to Speech" button.

**`ImageUploadPanel`** — A drag-and-drop zone (using `react-dropzone`) that accepts JPG, PNG, WEBP files. Shows a preview thumbnail of the uploaded image. Has an "Extract & Convert" button.

**`AudioPlayer`** — Wraps the native `<audio>` element. Receives a blob URL as a prop. Shows play/pause controls. Shows a "Download" anchor button (`<a href={blobUrl} download="speech.mp3">`).

**`StatusBar`** — Shows one of: idle, loading (spinner), success, or error state.

#### State shape (in `App.jsx`)

```js
{
  mode: "text" | "image",          // which input tab is active
  textInput: "",                   // current text typed by user
  imageFile: null,                 // File object from file picker
  imagePreviewUrl: "",             // local object URL for thumbnail
  audioBlobUrl: null,              // object URL for <audio> src
  status: "idle" | "loading" | "success" | "error",
  errorMessage: ""
}
```

#### Audio playback pattern

```js
// Revoke previous blob URL to prevent memory leaks on re-conversion
if (audioBlobUrl) URL.revokeObjectURL(audioBlobUrl);

const response = await fetch(`${API_BASE_URL}/api/synthesize`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ text: textInput }),
});

const blob = await response.blob();                   // audio/mpeg
const url = URL.createObjectURL(blob);                // blob:http://...
setAudioBlobUrl(url);                                 // set on <audio src={url}>
audioRef.current.play();                              // auto-play immediately
```

#### Cleanup

The primary cleanup happens before each new conversion (see above). The `useEffect` below is a safety net to release the URL on component unmount:

```js
useEffect(() => {
  return () => {
    if (audioBlobUrl) URL.revokeObjectURL(audioBlobUrl);
  };
}, [audioBlobUrl]);
```

---

### 4.2 Backend (FastAPI)

#### Responsibilities
- Expose two HTTP endpoints
- Accept text or image payloads
- For image inputs: run OCR to extract text
- Run TTS on the text to generate audio bytes
- Return the audio bytes as a streaming HTTP response

#### Endpoints

| Method | Path | Input | Output |
|---|---|---|---|
| `POST` | `/api/synthesize` | JSON `{ "text": "..." }` | `audio/mpeg` binary |
| `POST` | `/api/ocr-and-synthesize` | `multipart/form-data` with image file | `audio/mpeg` binary |
| `GET` | `/health` | — | `{ "status": "ok" }` |

#### Core modules

**`main.py`** — FastAPI app setup, CORS middleware, route registration.

**`routers/tts.py`** — Route handlers for `/api/synthesize` and `/api/ocr-and-synthesize`.

**`services/tts_service.py`** — Business logic for TTS. Accepts a string, returns `bytes`.

**`services/ocr_service.py`** — Business logic for OCR. Accepts an image file, returns extracted text string.

**`config.py`** — Environment variable loading (`TTS_ENGINE`, `MAX_TEXT_LENGTH`, etc.).

#### CORS setup

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # lock this down in production
    allow_methods=["*"],
    allow_headers=["*"],
)
```

#### Returning audio as a StreamingResponse

```python
import io
from fastapi.responses import StreamingResponse

audio_bytes = tts_service.synthesize(text)
buffer = io.BytesIO(audio_bytes)
buffer.seek(0)

return StreamingResponse(
    buffer,
    media_type="audio/mpeg",
    headers={"Content-Disposition": "inline; filename=speech.mp3"},
)
```

---

### 4.3 OCR Engine

#### Purpose
Extract machine-readable text from an uploaded image of printed content.

#### Primary option: `pytesseract` (Tesseract wrapper)

- Wraps Google's Tesseract engine
- Works offline
- Handles clean scans very well
- Requires Tesseract binary installed on the system

**Installation:**
```bash
# System dependency (Ubuntu/Debian)
sudo apt-get install tesseract-ocr

# Python package
pip install pytesseract Pillow
```

**Usage:**
```python
from PIL import Image
import pytesseract

def extract_text(image_bytes: bytes) -> str:
    image = Image.open(io.BytesIO(image_bytes))
    text = pytesseract.image_to_string(image)
    return text.strip()
```

#### Alternative option: `EasyOCR`

- Pure Python, no system binary needed
- Better accuracy on low-quality or skewed images
- Heavier (downloads model weights on first run ~500MB)
- Supports 80+ languages out of the box

**Installation:**
```bash
pip install easyocr
```

**Usage:**
```python
import easyocr

reader = easyocr.Reader(['en'])  # initialise once at startup

def extract_text(image_bytes: bytes) -> str:
    result = reader.readtext(image_bytes, detail=0)
    return " ".join(result).strip()
```

#### Recommendation for prototype

Use **pytesseract** for the prototype. Lighter, faster to set up, and sufficient for clean photos of printed text. Switch to EasyOCR if accuracy on real-world photos is unsatisfactory.

#### Image preprocessing (optional but helpful)

Before passing an image to Tesseract, converting it to grayscale and applying a light threshold improves accuracy on photos:

```python
from PIL import Image, ImageFilter

def preprocess(image: Image.Image) -> Image.Image:
    image = image.convert("L")                  # grayscale
    image = image.filter(ImageFilter.SHARPEN)   # sharpen edges
    return image
```

---

### 4.4 TTS Engine

#### Purpose
Convert a plain text string into an audio file (MP3 or WAV) represented as bytes.

#### Option A: `gTTS` (Google Text-to-Speech) — Recommended for prototype

- Uses Google's TTS API under the hood (free, no API key needed)
- Requires internet connection on the server
- Produces understandable, clear speech
- Returns MP3 bytes via an in-memory buffer

**Installation:**
```bash
pip install gTTS
```

**Usage:**
```python
import io
from gtts import gTTS

def synthesize(text: str, lang: str = "en") -> bytes:
    tts = gTTS(text=text, lang=lang, slow=False)
    buffer = io.BytesIO()
    tts.write_to_fp(buffer)
    buffer.seek(0)
    return buffer.read()
```

#### Option B: `pyttsx3` — Offline fallback

- Works fully offline (uses system TTS voices — SAPI5 on Windows, espeak on Linux, NSSpeechSynthesizer on macOS)
- Voice quality varies by OS and available system voices
- Cannot easily stream to a BytesIO buffer without extra work on Linux (espeak limitation)
- Best suited for local development on Windows or macOS

**Installation:**
```bash
pip install pyttsx3

# On Linux, also install:
sudo apt-get install espeak
```

**Usage (Windows/macOS):**
```python
import pyttsx3, io, tempfile, os

def synthesize(text: str) -> bytes:
    engine = pyttsx3.init()
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
        tmp_path = f.name
    engine.save_to_file(text, tmp_path)
    engine.runAndWait()
    with open(tmp_path, "rb") as f:
        audio_bytes = f.read()
    os.unlink(tmp_path)
    return audio_bytes
```

#### Option C: `Coqui TTS` — Better quality, heavier

- Best open-source voice quality
- Runs fully offline, no external API calls
- Heavy (~500MB+ model download on first run)
- Suitable if voice quality matters more in a later iteration

**Installation:**
```bash
pip install TTS
```

**Usage:**
```python
from TTS.api import TTS
import io, soundfile as sf
import numpy as np

tts_model = TTS("tts_models/en/ljspeech/tacotron2-DDC")

def synthesize(text: str) -> bytes:
    wav = tts_model.tts(text=text)
    buffer = io.BytesIO()
    sf.write(buffer, np.array(wav), samplerate=22050, format="WAV")
    buffer.seek(0)
    return buffer.read()
```

#### Engine comparison

| | gTTS | pyttsx3 | Coqui TTS |
|---|---|---|---|
| Voice quality | Good | Fair–Poor | Very Good |
| Requires internet | Yes (server-side) | No | No |
| Setup complexity | Very easy | Easy | Medium |
| Model size | None | None | ~500MB+ |
| Output format | MP3 | MP3/WAV | WAV |
| Recommended for | Prototype | Local dev | V2+ |

#### Failover behavior

`tts_service.py` should try the engine specified by `TTS_ENGINE` (default: gTTS) first. If it raises an exception (e.g., network failure when using gTTS), the service automatically falls back to pyttsx3 and logs a warning. This means `TTS_ENGINE` is the *preferred* engine, not the *only* engine — the system degrades gracefully rather than failing entirely.

```python
import logging

logger = logging.getLogger(__name__)

def synthesize(text: str, lang: str = "en") -> bytes:
    try:
        return _synthesize_gtts(text, lang)
    except Exception as e:
        logger.warning(f"gTTS failed ({e}), falling back to pyttsx3")
        return _synthesize_pyttsx3(text)
```

---

## 5. API Contract

### `POST /api/synthesize`

Converts plain text to speech.

**Request:**
```
Content-Type: application/json

{
  "text": "Hello, this is a test of the text to speech system.",
  "lang": "en"   // optional, default "en"
}
```

**Response (success):**
```
HTTP 200
Content-Type: audio/mpeg
Content-Disposition: inline; filename=speech.mp3

<binary MP3 data>
```

**Response (error):**
```
HTTP 422
Content-Type: application/json

{
  "detail": "Text exceeds maximum allowed length of 5000 characters."
}
```

---

### `POST /api/ocr-and-synthesize`

Extracts text from an image and converts it to speech.

**Request:**
```
Content-Type: multipart/form-data

file: <image binary>   // JPG, PNG, or WEBP
lang: "en"             // optional field, default "en"
```

**Response (success):**
```
HTTP 200
Content-Type: audio/mpeg
Content-Disposition: inline; filename=speech.mp3
X-Extracted-Text: <url-encoded extracted text>   // optional header for debugging

<binary MP3 data>
```

**Response (error — no text found):**
```
HTTP 422
Content-Type: application/json

{
  "detail": "No text could be extracted from the provided image."
}
```

---

### `GET /health`

**Response:**
```
HTTP 200
Content-Type: application/json

{
  "status": "ok",
  "tts_engine": "gtts",
  "ocr_engine": "tesseract"
}
```

---

## 6. Data Flow Diagrams

### 6.1 Text Input Flow

```
User types text
      │
      ▼
[React] Validate: text not empty, length ≤ 5000 chars
      │
      ▼ POST /api/synthesize  { text: "..." }
      │
[FastAPI] Validate payload (Pydantic model)
      │
      ▼
[tts_service.synthesize(text)]
      │  ┌── gTTS: calls Google TTS API → returns MP3 bytes
      │  └── pyttsx3: uses system TTS → saves temp file → reads bytes
      │
      ▼
[FastAPI] Return StreamingResponse(audio_bytes, media_type="audio/mpeg")
      │
      ▼
[React] response.blob() → URL.createObjectURL(blob)
      │
      ▼
[React] set <audio src={blobUrl}> → audio.play()
      │
      ▼
User hears speech
```

### 6.2 Image Input Flow

```
User uploads image
      │
      ▼
[React] Validate: file is JPG/PNG/WEBP, size ≤ 10MB
      │  Show image thumbnail preview
      │
      ▼ POST /api/ocr-and-synthesize  (multipart: image file)
      │
[FastAPI] Read file bytes from request
      │
      ▼
[ocr_service.extract_text(image_bytes)]
      │  ┌── Pillow opens image
      │  ├── Optional: preprocess (grayscale, sharpen)
      │  └── pytesseract.image_to_string(image) → plain text
      │
[FastAPI] Validate: extracted text not empty AND length ≤ MAX_TEXT_LENGTH
      │
      ▼
[tts_service.synthesize(extracted_text)]
      │
      ▼
[FastAPI] Return StreamingResponse(audio_bytes, media_type="audio/mpeg")
      │
      ▼
[React] response.blob() → URL.createObjectURL(blob)
      │
      ▼
[React] set <audio src={blobUrl}> → audio.play()
      │
      ▼
User hears speech from the image's text
```

---

## 7. Technology Stack

### Frontend

| Category | Technology | Version | Purpose |
|---|---|---|---|
| Framework | React | 18.x | UI rendering |
| Build tool | Vite | 5.x | Fast dev server + bundler |
| HTTP client | `fetch` (native) | — | API calls |
| File upload | react-dropzone | 14.x | Drag-and-drop image upload |
| Styling | CSS Modules or Tailwind CSS | — | Component styling |
| Audio playback | Native `<audio>` + Web Audio API | — | In-browser playback |

### Backend

| Category | Technology | Version | Purpose |
|---|---|---|---|
| Framework | FastAPI | 0.111.x | HTTP API server |
| ASGI server | Uvicorn | 0.29.x | Run FastAPI in production |
| Data validation | Pydantic v2 | 2.x | Request/response models |
| TTS (default) | gTTS | 2.5.x | Text-to-speech synthesis |
| TTS (offline) | pyttsx3 | 2.90 | Offline TTS fallback |
| OCR | pytesseract | 0.3.x | Tesseract Python bindings |
| Image processing | Pillow | 10.x | Open and preprocess images |
| Env config | python-dotenv | 1.x | Load `.env` variables |

### Infrastructure

| Service | Free Tier | Purpose |
|---|---|---|
| Vercel | Yes | Host React frontend |
| Railway | Yes (limited hours) | Host FastAPI backend |
| Render | Yes (spins down after 15min) | Alternative backend host |
| Fly.io | Yes (3 shared VMs) | Alternative backend host |

---

## 8. Directory Structure

```
voiceit/
├── frontend/                     # React application
│   ├── public/
│   │   └── favicon.ico
│   ├── src/
│   │   ├── components/
│   │   │   ├── TextInputPanel.jsx
│   │   │   ├── ImageUploadPanel.jsx
│   │   │   ├── AudioPlayer.jsx
│   │   │   └── StatusBar.jsx
│   │   ├── App.jsx               # Root component + all state
│   │   ├── main.jsx              # React entry point
│   │   ├── api.js                # fetch wrappers for both endpoints
│   │   └── styles/
│   │       └── App.css
│   ├── .env                      # VITE_API_BASE_URL=http://localhost:8000
│   ├── vite.config.js
│   └── package.json
│
├── backend/                      # FastAPI application
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py               # App factory, CORS, routers
│   │   ├── config.py             # Settings from env vars
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   └── tts.py            # Route handlers
│   │   └── services/
│   │       ├── __init__.py
│   │       ├── tts_service.py    # TTS logic
│   │       └── ocr_service.py    # OCR logic
│   ├── tests/
│   │   ├── test_tts.py
│   │   └── test_ocr.py
│   ├── requirements.txt
│   ├── .env                      # TTS_ENGINE=gtts, MAX_TEXT_LENGTH=5000
│   └── Procfile                  # web: uvicorn app.main:app --host 0.0.0.0 --port $PORT
│
└── README.md
```

---

## 9. Environment & Configuration

### Frontend `.env`

```env
VITE_API_BASE_URL=http://localhost:8000
```

In production, set this to your deployed backend URL, e.g.:
```env
VITE_API_BASE_URL=https://voiceit-backend.railway.app
```

### Backend `.env`

```env
# TTS engine: "gtts" | "pyttsx3" | "coqui"
TTS_ENGINE=gtts

# Maximum allowed text length in characters
MAX_TEXT_LENGTH=5000

# Maximum allowed image file size in MB
MAX_IMAGE_SIZE_MB=10

# OCR engine: "tesseract" | "easyocr"
OCR_ENGINE=tesseract

# Allowed CORS origins (comma-separated); use * for prototype
CORS_ORIGINS=*

# Path to Tesseract binary (Windows users must set this)
TESSERACT_CMD=tesseract
# Windows example: TESSERACT_CMD=C:/Program Files/Tesseract-OCR/tesseract.exe
```

### `config.py` (backend)

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    tts_engine: str = "gtts"
    max_text_length: int = 5000
    max_image_size_mb: int = 10
    ocr_engine: str = "tesseract"
    cors_origins: str = "*"
    tesseract_cmd: str = "tesseract"

    class Config:
        env_file = ".env"

settings = Settings()
```

---

## 10. Build & Run Instructions

### Prerequisites

- Node.js 18+
- Python 3.11+
- Tesseract OCR binary (for OCR feature)
  - Ubuntu/Debian: `sudo apt-get install tesseract-ocr`
  - macOS: `brew install tesseract`
  - Windows: Download installer from https://github.com/tesseract-ocr/tessdoc — then set `TESSERACT_CMD` in your `.env` to the full path of `tesseract.exe`

### Backend setup

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt

# Copy and edit environment file
cp .env.example .env

# Run development server
uvicorn app.main:app --reload --port 8000
```

Backend will be available at: `http://localhost:8000`
Interactive API docs: `http://localhost:8000/docs`

### Frontend setup

```bash
cd frontend
npm install

# Copy and edit environment file
cp .env.example .env
# Ensure VITE_API_BASE_URL=http://localhost:8000

npm run dev
```

Frontend will be available at: `http://localhost:5173`

### `requirements.txt`

```
fastapi==0.111.0
uvicorn[standard]==0.29.0
pydantic==2.7.1
pydantic-settings==2.2.1
python-multipart==0.0.9
python-dotenv==1.0.1
gTTS==2.5.1
pyttsx3==2.90
pytesseract==0.3.10
Pillow==10.3.0
slowapi==0.1.9
```

---

## 11. Deployment Guide

### Step 1 — Deploy the backend to Railway

1. Push the `backend/` folder to a GitHub repository
2. Go to [railway.app](https://railway.app) → New Project → Deploy from GitHub
3. Select the repo
4. Set the following environment variables in Railway's dashboard:
   - `TTS_ENGINE=gtts`
   - `MAX_TEXT_LENGTH=5000`
   - `OCR_ENGINE=tesseract`
   - `CORS_ORIGINS=*`
5. Railway will detect the `Procfile` and run: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
6. Note the generated URL, e.g. `https://voiceit-backend.up.railway.app`

> **Important:** Tesseract is not pre-installed on Railway's default image. You must add a `nixpacks.toml` to install it:
> ```toml
> [phases.setup]
> nixPkgs = ["tesseract"]
> ```

### Step 2 — Deploy the frontend to Vercel

1. Push the `frontend/` folder to a GitHub repository
2. Go to [vercel.com](https://vercel.com) → New Project → Import from GitHub
3. Select the repo
4. Add an environment variable:
   - `VITE_API_BASE_URL=https://voiceit-backend.up.railway.app`
5. Click Deploy
6. Vercel will run `npm run build` and host the output

Once deployed, the app is accessible from any device at the Vercel-generated URL.

### Alternative backends

| Platform | Notes |
|---|---|
| **Render** | Free tier works; service sleeps after 15 minutes of inactivity — first request takes ~30 seconds to wake |
| **Fly.io** | More configuration needed (`fly.toml`); 3 free shared VMs; does not sleep |
| **Google Cloud Run** | Free tier exists; requires Docker image; best long-term option if usage grows |

---

## 12. Error Handling Strategy

### Rate Limiting

To prevent abuse (and avoid getting the server's IP blocked by Google's TTS API), both POST endpoints are rate-limited using `slowapi`. The default limit is **10 requests per minute per IP address**.

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
```

When a client exceeds the limit, the server returns `HTTP 429 Too Many Requests` with a `Retry-After` header.

### Frontend

| Scenario | Handling |
|---|---|
| Text input is empty | Disable submit button; show inline validation message |
| Text exceeds 5000 chars | Show character counter turning red; disable submit |
| Image file type not supported | Show error immediately in the upload zone |
| Image file too large (>10MB) | Show error immediately in the upload zone |
| API request fails (network error) | Show "Could not reach the server. Please try again." |
| API returns 422 (validation error) | Show the `detail` message from the API response |
| API returns 429 (rate limited) | Show "Too many requests. Please wait a moment and try again." |
| API returns 500 | Show "Something went wrong on the server." |
| OCR returns no text | Show "No text could be found in this image. Try a clearer photo." |

### Backend

| Scenario | HTTP status | Response |
|---|---|---|
| Text too long | 422 | `{ "detail": "Text exceeds maximum length of 5000 characters." }` |
| Unsupported image format | 415 | `{ "detail": "Unsupported file type. Please upload JPG, PNG, or WEBP." }` |
| Image too large | 413 | `{ "detail": "File size exceeds 10MB limit." }` |
| OCR extracts empty string | 422 | `{ "detail": "No text could be extracted from the provided image." }` |
| OCR text too long | 422 | `{ "detail": "Extracted text is too long (N chars). Maximum is 5000." }` |
| Rate limit exceeded | 429 | `{ "detail": "Rate limit exceeded. Try again in X seconds." }` |
| TTS engine error | 500 | `{ "detail": "Audio synthesis failed. Please try again." }` |
| Unhandled exception | 500 | Generic error (logged server-side) |

All backend errors are logged to stdout with a timestamp and request ID for debugging.

---

## 13. Limitations & Known Constraints

### OCR limitations

- Tesseract performs best on clean, high-contrast, straight text (typed documents, printed books)
- Handwriting is not supported and results will be poor
- Skewed or low-resolution images produce degraded output
- Multi-column layouts (newspapers, magazines) may produce garbled word ordering
- Non-Latin scripts require additional Tesseract language packs

### TTS limitations

- gTTS requires an active internet connection on the server — if Google's API is unavailable, synthesis fails
- pyttsx3 voice quality is very basic (robotic); voice variety depends on OS-installed voices
- Neither gTTS nor pyttsx3 support SSML (Speech Synthesis Markup Language) for pauses, emphasis, or inflection
- Very long texts (thousands of words) may take several seconds to synthesize

### Deployment limitations

- Railway's free tier has limited monthly usage hours; the app will stop if hours run out
- Render's free tier sleeps after 15 minutes of inactivity; first request after sleep takes ~30 seconds
- Tesseract must be explicitly installed on most cloud hosts via a build configuration file

### Audio format

- gTTS produces MP3, which is universally supported in browsers
- pyttsx3 on Linux produces WAV; the frontend's `<audio>` element handles WAV as well, but the `Content-Type` header in the backend must be set to `audio/wav` accordingly

---

## 14. Future Improvements (Post-Prototype)

### Short-term (V1.1)

- [ ] Add a language selector so the user can choose between English, Spanish, French, etc. (gTTS supports 30+ languages)
- [ ] Display the extracted OCR text in the UI before/after conversion (so the user can edit it before synthesis)
- [ ] Add a speech speed control (gTTS has a `slow=True` option)
- [ ] Show estimated synthesis time for long texts

### Medium-term (V2)

- [ ] Replace gTTS with Coqui TTS for higher-quality offline voice synthesis
- [ ] Add EasyOCR as the default OCR engine for better real-world image support
- [ ] Support PDF upload (extract all text pages, convert to a single audio file)
- [ ] Add waveform visualization (using the Web Audio API `AnalyserNode`)
- [ ] Support chunked audio streaming (synthesize and return audio as it's generated, reducing time-to-first-sound for long texts)

### Long-term (V3+)

- [ ] User accounts and conversion history
- [ ] Voice selection (multiple TTS voices)
- [ ] Pronunciation dictionary (handle acronyms, abbreviations, proper nouns)
- [ ] Progressive Web App (PWA) for installability on mobile
- [ ] On-device TTS using the browser's built-in Web Speech API (zero backend required for simple text input)

---

## 15. Dependency Reference

### Python packages

| Package | Install | Purpose |
|---|---|---|
| `fastapi` | `pip install fastapi` | Web framework |
| `uvicorn[standard]` | `pip install uvicorn[standard]` | ASGI server |
| `pydantic` | included with fastapi | Data validation |
| `pydantic-settings` | `pip install pydantic-settings` | Settings from env vars |
| `python-multipart` | `pip install python-multipart` | Multipart form parsing (file upload) |
| `python-dotenv` | `pip install python-dotenv` | Load `.env` files |
| `gTTS` | `pip install gTTS` | Google TTS wrapper |
| `pyttsx3` | `pip install pyttsx3` | Offline TTS |
| `pytesseract` | `pip install pytesseract` | Tesseract OCR Python binding |
| `Pillow` | `pip install Pillow` | Image opening and preprocessing |
| `slowapi` | `pip install slowapi` | Rate limiting for FastAPI endpoints |
| `easyocr` | `pip install easyocr` | Alternative OCR engine (optional) |
| `TTS` | `pip install TTS` | Coqui TTS (optional, heavy) |

### System dependencies

| Dependency | Install | Purpose |
|---|---|---|
| Tesseract OCR | `sudo apt-get install tesseract-ocr` | OCR engine binary (required for pytesseract) |
| espeak | `sudo apt-get install espeak` | Required by pyttsx3 on Linux |

### Node packages

| Package | Install | Purpose |
|---|---|---|
| `react` | included in Vite template | UI framework |
| `react-dom` | included in Vite template | DOM rendering |
| `react-dropzone` | `npm install react-dropzone` | Drag-and-drop file upload |
| `vite` | included in Vite template | Build tool and dev server |

---

## 16. Implementation Checklist

Use this as a progress tracker when building the project.

### Backend

- [ ] Initialise FastAPI project with Vite-equivalent (`fastapi`, `uvicorn`)
- [ ] Create `config.py` with `pydantic-settings`
- [ ] Set up CORS middleware in `main.py`
- [ ] Implement `tts_service.py` with gTTS
- [ ] Write `POST /api/synthesize` endpoint returning `StreamingResponse`
- [ ] Test synthesis endpoint with `curl` or the `/docs` page
- [ ] Implement `ocr_service.py` with pytesseract
- [ ] Write `POST /api/ocr-and-synthesize` endpoint
- [ ] Test OCR endpoint with a sample image
- [ ] Add input validation (max length, file size, file type)
- [ ] Add error handling for empty OCR results and TTS failures
- [ ] Write basic unit tests for both services
- [ ] Add `Procfile` and `nixpacks.toml` for Railway deployment
- [ ] Deploy to Railway and verify `/health` endpoint

### Frontend

- [ ] Scaffold React project with Vite
- [ ] Install `react-dropzone`
- [ ] Create `api.js` with `synthesizeText()` and `ocrAndSynthesize()` functions
- [ ] Build `TextInputPanel` component with character counter
- [ ] Build `ImageUploadPanel` with drag-and-drop and image thumbnail
- [ ] Build `AudioPlayer` component with `<audio>` element and download button
- [ ] Build `StatusBar` component for loading / success / error states
- [ ] Wire everything together in `App.jsx`
- [ ] Test text-to-speech end-to-end against local backend
- [ ] Test image-upload-to-speech end-to-end against local backend
- [ ] Set `VITE_API_BASE_URL` to production backend URL
- [ ] Deploy to Vercel and verify on a mobile device

### Done 🎉

When all boxes above are ticked, the prototype is complete and accessible from any device.
