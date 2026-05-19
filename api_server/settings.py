from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import requests
from dotenv import load_dotenv


def _load_env_files() -> None:
    base_dir = Path(__file__).resolve().parent
    candidates = (
        base_dir / ".env",
        base_dir.parent / ".env",
    )
    for candidate in candidates:
        if candidate.exists():
            load_dotenv(candidate, override=False)


_load_env_files()


@dataclass(frozen=True)
class AppSettings:
    database_url: str
    secret_key: str
    jwt_algorithm: str
    access_token_expiry_days: int
    google_client_id: str | None
    cors_origins: tuple[str, ...]
    groq_api_key: str | None
    groq_model: str
    groq_vision_model: str
    gemini_api_key: str | None
    gemini_model: str
    ollama_url: str
    ollama_model: str
    ollama_vision_model: str


@lru_cache(maxsize=1)
def get_settings() -> AppSettings:
    raw_origins = os.getenv("CORS_ORIGINS", "*")
    origins = tuple(origin.strip() for origin in raw_origins.split(",") if origin.strip()) or ("*",)
    return AppSettings(
        database_url=os.getenv("DATABASE_URL", "sqlite:///./yojana.db"),
        secret_key=os.getenv("APP_SECRET_KEY", "super_secret_key_for_development_only"),
        jwt_algorithm=os.getenv("JWT_ALGORITHM", "HS256"),
        access_token_expiry_days=int(os.getenv("ACCESS_TOKEN_EXPIRY_DAYS", "7")),
        google_client_id=os.getenv("GOOGLE_CLIENT_ID") or None,
        cors_origins=origins,
        groq_api_key=os.getenv("GROQ_API_KEY") or None,
        groq_model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        groq_vision_model=os.getenv("GROQ_VISION_MODEL", "llama-3.2-11b-vision-preview"),
        gemini_api_key=os.getenv("GEMINI_API_KEY") or None,
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-2.0-flash"),
        ollama_url=os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/"),
        ollama_model=os.getenv("OLLAMA_MODEL", "llama3"),
        ollama_vision_model=os.getenv("OLLAMA_VISION_MODEL", "llava"),
    )


def get_ai_provider_status() -> dict:
    settings = get_settings()
    ollama_reachable = False
    try:
        response = requests.get(f"{settings.ollama_url}/api/tags", timeout=2)
        ollama_reachable = response.ok
    except requests.RequestException:
        ollama_reachable = False

    return {
        "chat_order": ["groq", "gemini", "ollama"],
        "vision_order": ["groq", "gemini", "ollama"],
        "providers": {
            "groq": {
                "configured": bool(settings.groq_api_key),
                "reachable": bool(settings.groq_api_key),
                "model": settings.groq_model,
                "vision_model": settings.groq_vision_model,
                "mode": "cloud",
                "quota_note": "Free tier is limited daily by Groq.",
            },
            "gemini": {
                "configured": bool(settings.gemini_api_key),
                "reachable": bool(settings.gemini_api_key),
                "model": settings.gemini_model,
                "mode": "cloud",
                "quota_note": "Free tier is limited daily by Google Gemini.",
            },
            "ollama": {
                "configured": True,
                "reachable": ollama_reachable,
                "model": settings.ollama_model,
                "vision_model": settings.ollama_vision_model,
                "mode": "local",
                "quota_note": "Local Ollama has no daily API quota, but depends on your machine.",
            },
        },
    }
