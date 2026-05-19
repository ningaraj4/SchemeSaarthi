from __future__ import annotations

import base64
import os
import tempfile
from dataclasses import dataclass

import google.generativeai as genai
import requests as http

from ..settings import get_settings


@dataclass
class ProviderResult:
    text: str
    provider: str
    model: str


def _configure_gemini() -> None:
    settings = get_settings()
    if settings.gemini_api_key:
        genai.configure(api_key=settings.gemini_api_key)


def _to_openai_history(history: list[dict] | None) -> list[dict]:
    messages = []
    for item in history or []:
        role = item.get("role", "user")
        if role == "model":
            role = "assistant"
        content = item.get("content", "").strip()
        if role in {"user", "assistant"} and content:
            messages.append({"role": role, "content": content})
    return messages


def _to_gemini_history(history: list[dict] | None) -> list[dict]:
    messages = []
    for item in history or []:
        role = item.get("role", "user")
        if role == "assistant":
            role = "model"
        content = item.get("content", "").strip()
        if role in {"user", "model"} and content:
            messages.append({"role": role, "parts": [{"text": content}]})
    return messages


def _call_groq_text(system_prompt: str, user_prompt: str, history: list[dict] | None) -> ProviderResult:
    settings = get_settings()
    if not settings.groq_api_key:
        raise RuntimeError("GROQ_API_KEY is not configured.")

    from groq import Groq

    client = Groq(api_key=settings.groq_api_key)
    response = client.chat.completions.create(
        model=settings.groq_model,
        messages=[
            {"role": "system", "content": system_prompt},
            *_to_openai_history(history),
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
        max_tokens=1200,
    )
    return ProviderResult(
        text=response.choices[0].message.content.strip(),
        provider="groq",
        model=settings.groq_model,
    )


def _call_gemini_text(system_prompt: str, user_prompt: str, history: list[dict] | None) -> ProviderResult:
    settings = get_settings()
    if not settings.gemini_api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured.")

    _configure_gemini()
    model = genai.GenerativeModel(
        model_name=settings.gemini_model,
        system_instruction=system_prompt,
    )
    chat = model.start_chat(history=_to_gemini_history(history))
    response = chat.send_message(user_prompt)
    return ProviderResult(
        text=(response.text or "").strip(),
        provider="gemini",
        model=settings.gemini_model,
    )


def _call_ollama_text(system_prompt: str, user_prompt: str, history: list[dict] | None) -> ProviderResult:
    settings = get_settings()
    response = http.post(
        f"{settings.ollama_url}/api/chat",
        json={
            "model": settings.ollama_model,
            "messages": [
                {"role": "system", "content": system_prompt},
                *_to_openai_history(history),
                {"role": "user", "content": user_prompt},
            ],
            "stream": False,
        },
        timeout=120,
    )
    if response.status_code != 200:
        raise RuntimeError(f"Ollama returned {response.status_code}: {response.text[:200]}")
    payload = response.json()
    return ProviderResult(
        text=payload["message"]["content"].strip(),
        provider="ollama",
        model=settings.ollama_model,
    )


def generate_text_with_fallback(
    system_prompt: str,
    user_prompt: str,
    history: list[dict] | None = None,
) -> tuple[ProviderResult | None, list[str]]:
    errors: list[str] = []
    callers = (
        ("groq", _call_groq_text),
        ("gemini", _call_gemini_text),
        ("ollama", _call_ollama_text),
    )
    for provider_name, caller in callers:
        try:
            return caller(system_prompt, user_prompt, history), errors
        except Exception as exc:
            errors.append(f"{provider_name}: {exc}")
    return None, errors


def _call_groq_vision(file_bytes: bytes, mime_type: str, prompt: str) -> ProviderResult:
    settings = get_settings()
    if not settings.groq_api_key:
        raise RuntimeError("GROQ_API_KEY is not configured.")

    from groq import Groq

    client = Groq(api_key=settings.groq_api_key)
    image_b64 = base64.standard_b64encode(file_bytes).decode("utf-8")
    response = client.chat.completions.create(
        model=settings.groq_vision_model,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:{mime_type};base64,{image_b64}"},
                    },
                    {"type": "text", "text": prompt},
                ],
            }
        ],
        temperature=0.1,
        max_tokens=1200,
    )
    return ProviderResult(
        text=response.choices[0].message.content.strip(),
        provider="groq",
        model=settings.groq_vision_model,
    )


def _call_gemini_vision(file_bytes: bytes, filename: str, mime_type: str, prompt: str) -> ProviderResult:
    settings = get_settings()
    if not settings.gemini_api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured.")

    _configure_gemini()
    suffix = os.path.splitext(filename or "document")[1] or ".jpg"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
        tmp_file.write(file_bytes)
        tmp_path = tmp_file.name

    try:
        uploaded_file = genai.upload_file(tmp_path, mime_type=mime_type)
        model = genai.GenerativeModel(model_name=settings.gemini_model)
        response = model.generate_content([uploaded_file, prompt])
        return ProviderResult(
            text=(response.text or "").strip(),
            provider="gemini",
            model=settings.gemini_model,
        )
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


def _call_ollama_vision(file_bytes: bytes, prompt: str) -> ProviderResult:
    settings = get_settings()
    image_b64 = base64.standard_b64encode(file_bytes).decode("utf-8")
    response = http.post(
        f"{settings.ollama_url}/api/generate",
        json={
            "model": settings.ollama_vision_model,
            "prompt": prompt,
            "images": [image_b64],
            "stream": False,
        },
        timeout=120,
    )
    if response.status_code != 200:
        raise RuntimeError(f"Ollama returned {response.status_code}: {response.text[:200]}")
    payload = response.json()
    return ProviderResult(
        text=payload.get("response", "").strip(),
        provider="ollama",
        model=settings.ollama_vision_model,
    )


def generate_vision_with_fallback(
    file_bytes: bytes,
    filename: str,
    mime_type: str,
    prompt: str,
) -> tuple[ProviderResult | None, list[str]]:
    errors: list[str] = []
    callers = (
        ("groq", lambda: _call_groq_vision(file_bytes, mime_type, prompt)),
        ("gemini", lambda: _call_gemini_vision(file_bytes, filename, mime_type, prompt)),
        ("ollama", lambda: _call_ollama_vision(file_bytes, prompt)),
    )
    for provider_name, caller in callers:
        try:
            return caller(), errors
        except Exception as exc:
            errors.append(f"{provider_name}: {exc}")
    return None, errors
