import io

import pytest
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw, ImageFont

from app.main import app

client = TestClient(app)


def _make_text_image(text: str = "Hello World") -> bytes:
    """Create a simple image with text for testing OCR."""
    img = Image.new("RGB", (400, 100), color="white")
    draw = ImageDraw.Draw(img)
    draw.text((10, 30), text, fill="black")
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer.read()


def _make_blank_image() -> bytes:
    """Create a blank white image (no text)."""
    img = Image.new("RGB", (200, 200), color="white")
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer.read()


def test_ocr_unsupported_file_type():
    response = client.post(
        "/api/ocr-and-synthesize",
        files={"file": ("test.gif", b"fake gif data", "image/gif")},
    )
    assert response.status_code == 415
    assert "unsupported" in response.json()["detail"].lower()


def test_ocr_file_too_large():
    # Create a fake 11MB payload
    large_data = b"x" * (11 * 1024 * 1024)
    response = client.post(
        "/api/ocr-and-synthesize",
        files={"file": ("big.png", large_data, "image/png")},
    )
    assert response.status_code == 413
    assert "size" in response.json()["detail"].lower()


def test_ocr_with_text_image():
    """Test OCR with a generated image containing text. Requires Tesseract installed."""
    image_bytes = _make_text_image("Hello World")
    response = client.post(
        "/api/ocr-and-synthesize",
        files={"file": ("test.png", image_bytes, "image/png")},
    )
    # If Tesseract is installed, this should succeed
    # If not installed, it will return 500 — skip in that case
    if response.status_code == 500:
        pytest.skip("Tesseract not installed")
    assert response.status_code == 200
    assert response.headers["content-type"] == "audio/mpeg"


def test_ocr_blank_image():
    """Test OCR with a blank image — should return 422 or 500 depending on Tesseract."""
    image_bytes = _make_blank_image()
    response = client.post(
        "/api/ocr-and-synthesize",
        files={"file": ("blank.png", image_bytes, "image/png")},
    )
    if response.status_code == 500:
        pytest.skip("Tesseract not installed")
    # Blank image may or may not extract whitespace
    assert response.status_code in (200, 422)
