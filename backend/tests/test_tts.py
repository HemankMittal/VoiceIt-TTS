import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "tts_engine" in data
    assert "ocr_engine" in data


def test_synthesize_success():
    response = client.post(
        "/api/synthesize",
        json={"text": "Hello world", "lang": "en"},
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "audio/mpeg"
    assert len(response.content) > 0


def test_synthesize_empty_text():
    response = client.post(
        "/api/synthesize",
        json={"text": "   "},
    )
    assert response.status_code == 422


def test_synthesize_text_too_long():
    long_text = "a" * 5001
    response = client.post(
        "/api/synthesize",
        json={"text": long_text},
    )
    assert response.status_code == 422
    assert "maximum length" in response.json()["detail"].lower()


def test_synthesize_missing_text():
    response = client.post(
        "/api/synthesize",
        json={},
    )
    assert response.status_code == 422


def test_synthesize_markdown_text():
    response = client.post(
        "/api/synthesize",
        json={"text": "# Hello World\nThis is **bold** text.", "lang": "en"},
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "audio/mpeg"
    assert len(response.content) > 0

