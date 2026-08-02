import os
from pathlib import Path

# ── Paths ──────────────────────────────────────────────
BASE_DIR = Path(__file__).parent
CREDENTIALS_FILE = BASE_DIR / "credentials.json"
TOKEN_FILE = BASE_DIR / "token.json"
MEMORY_DIR = BASE_DIR / "memory_store"

# ── Local LLM ──────────────────────────────────────────
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_MODEL = "gemma3:4b"             # conversation
OLLAMA_ROUTER_MODEL = "qwen2.5:1.5b"   # tool routing — better JSON reliability
OLLAMA_KEEP_ALIVE = "10m"              # keep model loaded in RAM
# ── Gemini (primary conversational model — cloud, frees local RAM) ────
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = "gemini-flash-latest"
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta"

# ── Google OAuth scopes ────────────────────────────────
GOOGLE_SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/calendar",
]

# ── Weather ────────────────────────────────────────────
WEATHER_CITY = "Kolkata"
WEATHER_COUNTRY = "IN"

# ── News RSS feeds ─────────────────────────────────────
NEWS_FEEDS = {
    "ai":        "https://rss.nytimes.com/services/xml/rss/nyt/Technology.xml",
    "world":     "https://rss.nytimes.com/services/xml/rss/nyt/World.xml",
    "business":  "https://rss.nytimes.com/services/xml/rss/nyt/Business.xml",
    "science":   "https://rss.nytimes.com/services/xml/rss/nyt/Science.xml",
    "markets":   "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms",
}

# ── Morning digest ─────────────────────────────────────
DIGEST_HOUR = 7       # 7 AM
DIGEST_MINUTE = 0

# ── Memory ─────────────────────────────────────────────
MEMORY_COLLECTION = "aria_memory"
MAX_MEMORY_RESULTS = 5

# ── Voice ──────────────────────────────────────────────
WHISPER_MODEL = "base"        # tiny / base / small — base is best for your hardware
WAKE_WORD = "aria"
TTS_VOICE = "en-IN-NeerjaNeural"  # Indian English, edge-tts
