from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    tts_engine: str = "edge"
    tts_voice: str = "en-US-AriaNeural"
    max_text_length: int = 5000
    max_image_size_mb: int = 10
    ocr_engine: str = "tesseract"
    cors_origins: str = "*"
    tesseract_cmd: str = "tesseract"


settings = Settings()
