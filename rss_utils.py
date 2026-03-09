from __future__ import annotations

import feedparser

DEFAULT_RSS_FEEDS = {
    "BBC World": "https://feeds.bbci.co.uk/news/world/rss.xml",
    "Reuters World": "https://feeds.reuters.com/Reuters/worldNews",
    "Al Arabiya": "https://www.alarabiya.net/.mrss/ar.xml",
}


def load_rss_entries(feed_url: str, limit: int = 8) -> list[dict]:
    feed = feedparser.parse(feed_url)
    entries = []
    for item in feed.entries[:limit]:
        entries.append(
            {
                "title": getattr(item, "title", "Untitled"),
                "link": getattr(item, "link", ""),
                "published": getattr(item, "published", ""),
                "summary": getattr(item, "summary", ""),
            }
        )
    return entries
