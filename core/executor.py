from services.gmail_service import fetch_emails, summarize_emails
from services.calendar_service import fetch_events, format_events, create_event
from services.weather_service import fetch_weather, format_weather
from services.news_service import fetch_news, format_news
from core.memory import memory_store


async def execute_tool(tool: str, params: dict) -> str:
    if tool == "fetch_emails":
        emails = await fetch_emails(
            max_results=params.get("max_results", 5),
            query=params.get("query", "is:unread")
        )
        return await summarize_emails(emails)

    elif tool == "fetch_calendar_events":
        events = await fetch_events(max_results=params.get("max_results", 10))
        return await format_events(events)

    elif tool == "create_calendar_event":
        event = await create_event(
            title=params.get("title", "Untitled Event"),
            start_time=params["start_time"],
            end_time=params["end_time"],
            description=params.get("description", ""),
            location=params.get("location", "")
        )
        return f"Event created: '{event['title']}' at {event['start']}. Link: {event['link']}"

    elif tool == "fetch_weather":
        w = await fetch_weather()
        return await format_weather(w)

    elif tool == "fetch_news":
        articles = await fetch_news(
            category=params.get("category", "ai"),
            max_items=params.get("max_items", 5)
        )
        return await format_news(articles, params.get("category", "ai"))

    elif tool == "remember_fact":
        return memory_store.remember(
            fact=params.get("fact", ""),
            category=params.get("category", "general")
        )

    elif tool == "recall_memory":
        results = memory_store.recall(query=params.get("query", ""))
        if not results:
            return "No relevant memories found."
        return "\n".join(f"- {r}" for r in results)
    return None
