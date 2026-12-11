"""Search and content filtering for NewsSphere articles."""
from datetime import datetime, timedelta, timezone


def filter_and_sort_articles(
    articles: list[dict],
    query: str = "",
    category: str = "All",
    source: str = "All",
    date_filter: str = "All Time",
    sort_by: str = "Relevance",
) -> list[dict]:
    """Filter articles by keyword, category, source, and date, then sort."""
    results = list(articles)

    if query.strip():
        q = query.strip().lower()
        results = [
            a
            for a in results
            if q in a["title"].lower()
            or q in a["description"].lower()
            or q in a["category"].lower()
            or q in a["source"].lower()
        ]

    if category and category != "All":
        results = [a for a in results if a["category"] == category]

    if source and source != "All":
        results = [a for a in results if a["source"] == source]

    now = datetime.now(timezone.utc)
    if date_filter == "Last 24 Hours":
        cutoff = now - timedelta(days=1)
        results = [a for a in results if _ensure_utc(a["published_at"]) >= cutoff]
    elif date_filter == "Last 7 Days":
        cutoff = now - timedelta(days=7)
        results = [a for a in results if _ensure_utc(a["published_at"]) >= cutoff]

    if sort_by == "Latest":
        results.sort(key=lambda x: _ensure_utc(x["published_at"]), reverse=True)
    elif sort_by == "Popularity":
        results.sort(key=lambda x: x.get("popularity_score", 0.0), reverse=True)
    elif sort_by == "Relevance":
        results.sort(key=lambda x: x.get("relevance_score", x.get("popularity_score", 0.0)), reverse=True)

    return results


def _ensure_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt
