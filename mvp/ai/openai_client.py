"""Thin OpenAI client wrapper with graceful fallbacks.

Respects the absolute .env path you provided and supports both the new
`openai` SDK (v1+) and a stubbed fallback when no API key is present.
"""

import os

try:
    from dotenv import load_dotenv
except Exception:  # optional
    def load_dotenv(*args, **kwargs):
        return False


def load_env():
    load_dotenv("/Users/vikrambandugula/Desktop/dexter/DrPhishSaaS/.env")
    load_dotenv()


def get_model() -> str:
    # Prefer user-provided model, otherwise pick a widely available default
    return os.getenv("OPENAI_MODEL", "gpt-4o-mini")


def _chat_v1(messages, temperature: float):
    # New SDK pattern
    try:
        from openai import OpenAI  # type: ignore
    except Exception:  # pragma: no cover
        return None
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    # Try requested model, then fallbacks
    models = [get_model(), "gpt-4o-mini", "gpt-4o", "gpt-3.5-turbo"]
    seen = set()
    for m in models:
        if not m or m in seen:
            continue
        seen.add(m)
        try:
            resp = client.chat.completions.create(
                model=m, messages=messages, temperature=temperature
           