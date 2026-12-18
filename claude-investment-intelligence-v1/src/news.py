import feedparser

FEEDS = [
    ("CNBC Top News", "https://www.cnbc.com/id/100003114/device/rss/rss.html"),
    ("Investing.com", "https://www.investing.com/rss/news_25.rss"),
]

def get_news(limit=20):
    articles = []
    for source, url in FEEDS:
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries[:limit]:
                articles.append({
                    "source": source,
                    "title": entry.get("title", "Untitled"),
                    "link": entry.get("link", ""),
                    "published": entry.get("published", entry.get("updated", "Date unavailable")),
                    "summary": entry.get("summary", "")
                })
        except Exception:
            continue
    return articles[:limit]
