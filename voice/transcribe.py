import httpx
import base64
import re
from config import GEMINI_API_KEY, GEMINI_MODEL, GEMINI_BASE_URL


async def transcribe_audio(audio_bytes: bytes) -> str:
    encoded = base64.b64encode(audio_bytes).decode('utf-8')

    payload = {
        "contents": [{
            "role": "user",
            "parts": [
                {"text": "Transcribe this audio exactly. Output ONLY the spoken words, nothing else. No quotes, no commentary."},
                {"inline_data": {"mime_type": "audio/wav", "data": encoded}}
            ]
        }]
    }

    url = f"{GEMINI_BASE_URL}/models/{GEMINI_MODEL}:generateContent"
    headers = {"Content-Type": "application/json",
               "X-goog-api-key": GEMINI_API_KEY}

    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(url, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()

    return data["candidates"][0]["content"]["parts"][0]["text"].strip()


def strip_wake_phrase(text: str) -> str:
    """Remove a leading 'hey aria' if present — Gemini transcribes it literally."""
    cleaned = re.sub(
        r'^\s*hey,?\s*aria[,:]?\s*', '', text, flags=re.IGNORECASE)
    return cleaned.strip()
