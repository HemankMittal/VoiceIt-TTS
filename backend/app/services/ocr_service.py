import io
import logging

import pytesseract
from PIL import Image, ImageFilter

from app.config import settings

logger = logging.getLogger(__name__)

# Configure Tesseract binary path
pytesseract.pytesseract.tesseract_cmd = settings.tesseract_cmd


def preprocess(image: Image.Image) -> Image.Image:
    """Convert to grayscale and sharpen for better OCR accuracy."""
    image = image.convert("L")
    image = image.filter(ImageFilter.SHARPEN)
    return image


def extract_text(image_bytes: bytes) -> str:
    """Extract text from image bytes using Tesseract OCR."""
    image = Image.open(io.BytesIO(image_bytes))
    image = preprocess(image)
    text = pytesseract.image_to_string(image)
    return text.strip()
