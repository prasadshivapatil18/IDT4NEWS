"""News fetcher module: integrates GNews/NewsAPI with automatic Demo Mode fallback."""
import os
from datetime import datetime, timezone
import requests
from dotenv import load_dotenv
from database.db import get_db
from database.models import Article

load_dotenv()

GNEWS_API_KEY = os.getenv("GNEWS_API_KEY", "").strip()
NEWSAPI_KEY = os.getenv("NEWSAPI_KEY", "").strip()


def is_demo_mode() -> bool:
    """Return True if no external news API credentials are configured."""
    return not bool(GNEWS_API_KEY or NEWSAPI_KEY)


def fetch_live_news(category: str = "general", max_articles: int = 10) -> tuple[bool, str]:
    """Fetch live news from GNews or NewsAPI and store new articles in SQLite.

    Returns (fetched_live, status_message).
    """
    if is_demo_mode():
        return False, "Running in Demo Mode (no API key configured)."

    articles_data = []
    try:
        if GNEWS_API_KEY:
            resp = requests.get(
                "https://gnews.io/api/v4/top-headlines",
                params={"category": category.lower(), "lang": "en", "max": max_articles, "apikey": GNEWS_API_KEY},
                timeout=10,
            )
            resp.raise_for_status()
            for item in resp.json().get("articles", []):
                articles_data.append({
                    "title": item.get("title", "Untitled"),
                    "description": item.get("description") or item.get("title", ""),
                    "content": item.get("content") or item.get("description") or "",
                    "image_url": item.get("image") or "",
                    "source": item.get("source", {}).get("name", "GNews"),
                    "category": category.title(),
                    "published_at": datetime.now(timezone.utc),
                    "reading_time": max(2, len((item.get("content") or "").split()) // 200 + 2),
                    "popularity_score": 0.80,
                    "url": item.get("url", ""),
                })
        elif NEWSAPI_KEY:
            resp = requests.get(
                "https://newsapi.org/v2/top-headlines",
                params={"category": category.lower(), "language": "en", "pageSize": max_articles, "apiKey": NEWSAPI_KEY},
                timeout=10,
            )
            resp.raise_for_status()
            for item in resp.json().get("articles", []):
                if not item.get("title") or item.get("title") == "[Removed]":
                    continue
                articles_data.append({
                    "title": item["title"],
                    "description": item.get("description") or item["title"],
                    "content": item.get("content") or item.get("description") or "",
                    "image_url": item.get("urlToImage") or "",
                    "source": item.get("source", {}).get("name", "NewsAPI"),
                    "category": category.title(),
                    "published_at": datetime.now(timezone.utc),
                    "reading_time": max(2, len((item.get("content") or "").split()) // 200 + 2),
                    "popularity_score": 0.80,
                    "url": item.get("url", ""),
                })
    except Exception as exc:
        return False, f"API request failed ({exc}); using cached/demo articles."

    added = 0
    with get_db() as db:
        for data in articles_data:
            exists = db.query(Article).filter(Article.title == data["title"]).first()
            if not exists:
                db.add(Article(**data))
                added += 1

    return True, f"Fetched {added} new live articles."


def get_all_articles() -> list[dict]:
    """Return all articles from SQLite as a list of dicts."""
    with get_db() as db:
        rows = db.query(Article).order_by(Article.published_at.desc()).all()
        return [
            {
                "id": a.id,
                "title": a.title,
                "description": a.description,
                "content": a.content,
                "image_url": a.image_url,
                "source": a.source,
                "category": a.category,
                "published_at": a.published_at,
                "reading_time": a.reading_time,
                "popularity_score": a.popularity_score,
                "url": a.url,
            }
            for a in rows
        ]


def get_article_by_id(article_id: int) -> dict | None:
    """Return a single article dict by ID."""
    with get_db() as db:
        a = db.query(Article).filter(Article.id == article_id).first()
        if not a:
            return None
        return {
            "id": a.id,
            "title": a.title,
            "description": a.description,
            "content": a.content,
            "image_url": a.image_url,
            "source": a.source,
            "category": a.category,
            "published_at": a.published_at,
            "reading_time": a.reading_time,
            "popularity_score": a.popularity_score,
            "url": a.url,
        }


def get_distinct_sources() -> list[str]:
    """Return sorted list of unique news sources."""
    with get_db() as db:
        rows = db.query(Article.source).distinct().all()
        return sorted([r[0] for r in rows if r[0]])
