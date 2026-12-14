"""файл конфига приложения"""
import os
import shutil

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
MODEL = os.getenv("MODEL", "qwen3.5:4b")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./textfixer.db")
API_KEY = os.getenv("API_KEY") or None
USE_YANDEX = os.getenv("USE_YANDEX", "true").strip().lower() in {"1", "true", "yes", "on"}
TESSERACT_CMD = os.getenv("TESSERACT_CMD") or (
    shutil.which("tesseract")
    or (r"C:\Program Files\Tesseract-OCR\tesseract.exe" if os.name == "nt" else "tesseract")
)
MAX_FILE_MB = int(os.getenv("MAX_FILE_MB", "10"))
