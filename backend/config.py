"""Application configuration and supported vernacular language metadata."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, Any

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.getenv("DATA_DIR", str(BASE_DIR / "data")))
DATA_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_PATH = Path(os.getenv("DATABASE_PATH", str(DATA_DIR / "bhashavidya.db")))
FRONTEND_DIR = BASE_DIR / "frontend"

# Optional AI Provider API Keys (falls back gracefully to built-in offline engine if unset)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash").strip()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()

AI_PROVIDER_PREFERENCE = os.getenv("AI_PROVIDER", "auto").strip().lower()
APP_ENV = os.getenv("APP_ENV", "production").strip().lower()
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))

SUPPORTED_LANGUAGES: Dict[str, Dict[str, Any]] = {
    "en": {
        "code": "en",
        "name": "English",
        "native_name": "English",
        "speech_code": "en-IN",
        "script": "Latin",
        "direction": "ltr",
    },
    "kn": {
        "code": "kn",
        "name": "Kannada",
        "native_name": "ಕನ್ನಡ",
        "speech_code": "kn-IN",
        "script": "Kannada",
        "direction": "ltr",
    },
    "hi": {
        "code": "hi",
        "name": "Hindi",
        "native_name": "हिन्दी",
        "speech_code": "hi-IN",
        "script": "Devanagari",
        "direction": "ltr",
    },
    "ta": {
        "code": "ta",
        "name": "Tamil",
        "native_name": "தமிழ்",
        "speech_code": "ta-IN",
        "script": "Tamil",
        "direction": "ltr",
    },
    "te": {
        "code": "te",
        "name": "Telugu",
        "native_name": "తెలుగు",
        "speech_code": "te-IN",
        "script": "Telugu",
        "direction": "ltr",
    },
    "mr": {
        "code": "mr",
        "name": "Marathi",
        "native_name": "मराठी",
        "speech_code": "mr-IN",
        "script": "Devanagari",
        "direction": "ltr",
    },
    "bn": {
        "code": "bn",
        "name": "Bengali",
        "native_name": "বাংলা",
        "speech_code": "bn-IN",
        "script": "Bengali",
        "direction": "ltr",
    },
    "ml": {
        "code": "ml",
        "name": "Malayalam",
        "native_name": "മലയാളം",
        "speech_code": "ml-IN",
        "script": "Malayalam",
        "direction": "ltr",
    },
}

SUPPORTED_SUBJECTS = [
    "Environmental Studies (EVS)",
    "Science",
    "Mathematics",
    "Language Arts",
    "Social Studies",
]


def get_active_ai_mode() -> str:
    """Return which AI backend is currently active."""
    if AI_PROVIDER_PREFERENCE == "gemini" and GEMINI_API_KEY:
        return "gemini"
    if AI_PROVIDER_PREFERENCE == "openai" and OPENAI_API_KEY:
        return "openai"
    if AI_PROVIDER_PREFERENCE == "offline":
        return "offline_demo"
    if GEMINI_API_KEY:
        return "gemini"
    if OPENAI_API_KEY:
        return "openai"
    return "offline_demo"
