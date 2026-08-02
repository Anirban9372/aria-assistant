import asyncio
import feedparser
import html
from datetime import datetime
from config import NEWS_FEEDS


async def fetch_news(category: str = "ai", max_items: int = 5) -> list[dict]:
    """
    Fetch news from RSS feeds.
    category: key from NEWS_FEEDS in config.py
    """
    feed_url = NEWS_FEEDS.get(category)
    if not feed_url:
        return []

    loop = asyncio.get_event_loop()
    articles = await loop.run_in_executor(None, _parse_feed, feed_url, max_items)
    return articles


def _parse_feed(url: str, max_items: int) -> list[dict]:
    feed = feedparser.parse(url)
    articles = []

    for entry in feed.entries[:max_items]:
        articles.append({
            'title':   html.unescape(entry.get('title', 'No title')),
            'summary': html.unescape(entry.get('summary', '')[:300]),
            'link':    entry.get('link', ''),
            'published': entry.get('published', ''),
        })

    return articles


async def format_news(articles: list[dict], category: str) -> str:
    if not articles:
        return f"No news found for category: {category}"

    lines = [f"=== {category.upper()} NEWS ===\n"]
    for i, article in enumerate(articles, 1):
        lines.append(
            f"{i}. {article['title']}\n"
            f"   {article['summary'][:200]}...\n"
            f"   {article['published']}\n"
        )

    return "\n".join(lines)


async def fetch_all_news() -> dict:
    """Fetch all categories at once — used in morning digest"""
    tasks = {
        category: fetch_news(category, max_items=3)
        for category in NEWS_FEEDS.keys()
    }

    results = {}
    for category, coro in tasks.items():
        results[category] = await coro

    return results
