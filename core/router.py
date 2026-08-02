import json
import httpx
from datetime import datetime
from config import OLLAMA_BASE_URL, OLLAMA_ROUTER_MODEL, OLLAMA_KEEP_ALIVE

TOOL_CATALOG = """
Available tools:

1. fetch_emails - Read recent Gmail emails
   params: max_results (int, default 5), query (string, default "is:unread")

2. fetch_calendar_events - Read upcoming calendar events
   params: max_results (int, default 10)

3. create_calendar_event - Add a new event to Google Calendar
   params: title (string), start_time (ISO "YYYY-MM-DDTHH:MM:SS"),
           end_time (ISO "YYYY-MM-DDTHH:MM:SS"), description (optional), location (optional)

4. fetch_weather - Get current weather
   params: none

5. fetch_news - Get news headlines
   params: category (one of: ai, world, business, science, markets), max_items (int, default 5)
6. remember_fact - Store a fact permanently for future sessions
   params: fact (string), category (string, default "general")

7. recall_memory - Search past remembered facts
   params: query (string)

8. none - No tool needed, answer directly
   params: none

"""

ROUTER_PROMPT = """You are a tool router for ARIA, a personal assistant.
Decide which ONE tool (if any) is needed to answer the user's message.

{tool_catalog}

Current date and time: {current_time}

Respond with ONLY valid JSON, nothing else:
{{"tool": "tool_name", "params": {{...}}}}

User message: "{message}"
"""


def try_fast_route(message: str) -> dict | None:

    m = message.lower()

    if m.startswith("remember that ") or m.startswith("remember, ") or m.startswith("note that "):
        fact = message.split(
            " ", 2)[-1] if m.startswith("remember, ") else message.split(" ", 2)[-1]
        # cleaner: strip the trigger phrase directly
        for prefix in ["remember that ", "remember, ", "note that "]:
            if m.startswith(prefix):
                fact = message[len(prefix):]
                break
        return {"tool": "remember_fact", "params": {"fact": fact}}

    if any(w in m for w in ["weather", "temperature", "forecast"]):
        return {"tool": "fetch_weather", "params": {}}
    ...  # rest stays exactly the same
    """Catch obvious requests with keywords — skip the LLM call entirely"""
    m = message.lower()

    if any(w in m for w in ["weather", "temperature", "forecast"]):
        return {"tool": "fetch_weather", "params": {}}

    if any(w in m for w in ["unread", "inbox", "my email", "my mail"]):
        return {"tool": "fetch_emails", "params": {}}

    if any(w in m for w in ["my calendar", "my schedule", "upcoming event"]) \
       and not any(w in m for w in ["add", "create", "schedule a", "book"]):
        return {"tool": "fetch_calendar_events", "params": {}}

    if "news" in m or "headlines" in m:
        category = "ai"
        if "world" in m:
            category = "world"
        elif "business" in m or "market" in m:
            category = "business"
        elif "science" in m:
            category = "science"
        return {"tool": "fetch_news", "params": {"category": category}}

    return None


async def decide_tool(user_message: str) -> dict:
    fast = try_fast_route(user_message)
    if fast:
        return fast

    current_time = datetime.now().strftime("%A, %Y-%m-%d %H:%M")

    prompt = ROUTER_PROMPT.format(
        tool_catalog=TOOL_CATALOG,
        current_time=current_time,
        message=user_message
    )

    payload = {
        "model": OLLAMA_ROUTER_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "format": "json",
        "keep_alive": OLLAMA_KEEP_ALIVE
    }

    async with httpx.AsyncClient(timeout=90.0) as client:
        response = await client.post(f"{OLLAMA_BASE_URL}/api/chat", json=payload)
        response.raise_for_status()
        raw = response.json()["message"]["content"]

    try:
        decision = json.loads(raw)
        return decision if "tool" in decision else {"tool": "none", "params": {}}
    except json.JSONDecodeError:
        return {"tool": "none", "params": {}}
