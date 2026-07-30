import io
import logging

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.config import settings
from app.services import tts_service, ocr_service
from app.services.markdown_cleaner import clean_markdown

router = APIRouter()
limiter = Limiter(key_func=get_remote_address)
logger = logging.getLogger(__name__)


class SynthesizeRequest(BaseModel):
    text: str
    lang: str = "en"


@router.post("/synthesize")
@limiter.limit("10/minute")
async def synthesize(request: Request, body: SynthesizeRequest):
    cleaned_text = clean_markdown(body.text)
    if not cleaned_text.strip():
        raise HTTPException(status_code=422, detail="Text must not be empty.")

    if len(cleaned_text) > settings.max_text_length:
        raise HTTPException(
            status_code=422,
            detail=f"Text exceeds maximum length of {settings.max_text_length} characters.",
        )

    try:
        audio_bytes = await tts_service.synthesize(cleaned_text, body.lang)
    except Exception:
        logger.exception("Audio synthesis failed for /synthesize")
        raise HTTPException(
            status_code=500, detail="Audio synthesis failed. Please try again."
        )

    buffer = io.BytesIO(audio_bytes)
    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type="audio/mpeg",
        headers={"Content-Disposition": "inline; filename=speech.mp3"},
    )


ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}


@router.post("/ocr-and-synthesize")
@limiter.limit("10/minute")
async def ocr_and_synthesize(
    request: Request,
    file: UploadFile = File(...),
    lang: str = Form("en"),
):
    # Validate file type
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=415,
            detail="Unsupported file type. Please upload JPG, PNG, or WEBP.",
        )

    # Read and validate file size
    image_bytes = await file.read()
    max_bytes = settings.max_image_size_mb * 1024 * 1024
    if len(image_bytes) > max_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"File size exceeds {settings.max_image_size_mb}MB limit.",
        )

    # Extract text via OCR
    try:
        text = ocr_service.extract_text(image_bytes)
    except Exception:
        raise HTTPException(
            status_code=500, detail="OCR processing failed. Please try again."
        )

    if not text:
        raise HTTPException(
            status_code=422,
            detail="No text could be extracted from the provided image.",
        )

    cleaned_text = clean_markdown(text)
    if not cleaned_text.strip():
        raise HTTPException(
            status_code=422,
            detail="No readable text remaining after processing.",
        )

    if len(cleaned_text) > settings.max_text_length:
        raise HTTPException(
            status_code=422,
            detail=f"Extracted text is too long ({len(cleaned_text)} chars). Maximum is {settings.max_text_length}.",
        )

    # Synthesize speech
    try:
        audio_bytes = await tts_service.synthesize(cleaned_text, lang)
    except Exception:
        logger.exception("Audio synthesis failed for /ocr-and-synthesize")
        raise HTTPException(
            status_code=500, detail="Audio synthesis failed. Please try again."
        )

    buffer = io.BytesIO(audio_bytes)
    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type="audio/mpeg",
        headers={"Content-Disposition": "inline; filename=speech.mp3"},
    )
