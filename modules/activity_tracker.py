"""Tracks user reading, likes, dislikes, bookmarks, and searches."""
from datetime import datetime, timezone
from database.db import get_db
from database.models import UserActivity, Bookmark, Article


def log_activity(
    user_id: int,
    activity_type: str,
    article_id: int | None = None,
    reading_duration: int = 0,
    search_query: str | None = None,
) -> None:
    """Record a user activity event in SQLite."""
    with get_db() as db:
        # For like/dislike, toggle or replace opposite reaction
        if activity_type in ("like", "dislike") and article_id is not None:
            opposite = "dislike" if activity_type == "like" else "like"
            db.query(UserActivity).filter(
                UserActivity.user_id == user_id,
                UserActivity.article_id == article_id,
                UserActivity.activity_type == opposite,
            ).delete()
            existing = (
                db.query(UserActivity)
                .filter(
                    UserActivity.user_id == user_id,
                    UserActivity.article_id == article_id,
                    UserActivity.activity_type == activity_type,
                )
                .first()
            )
            if existing:
                db.delete(existing)
                return

        act = UserActivity(
            user_id=user_id,
            article_id=article_id,
            activity_type=activity_type,
            reading_duration=max(0, int(reading_duration)),
            search_query=search_query,
            timestamp=datetime.now(timezone.utc),
        )
        db.add(act)


def toggle_bookmark(user_id: int, article_id: int) -> bool:
    """Bookmark an article or remove bookmark if already bookmarked. Returns new state."""
    with get_db() as db:
        existing = (
            db.query(Bookmark)
            .filter(Bookmark.user_id == user_id, Bookmark.article_id == article_id)
            .first()
        )
        if existing:
            db.delete(existing)
            return False
        db.add(Bookmark(user_id=user_id, article_id=article_id))
        return True


def is_bookmarked(user_id: int, article_id: int) -> bool:
    with get_db() as db:
        return (
            db.query(Bookmark)
            .filter(Bookmark.user_id == user_id, Bookmark.article_id == article_id)
            .first()
            is not None
        )


def get_user_article_reaction(user_id: int, article_id: int) -> str | None:
    """Return 'like', 'dislike', or None for a user and article."""
    with get_db() as db:
        act = (
            db.query(UserActivity)
            .filter(
                UserActivity.user_id == user_id,
                UserActivity.article_id == article_id,
                UserActivity.activity_type.in_(["like", "dislike"]),
            )
            .first()
        )
        return act.activity_type if act else None


def get_bookmarked_articles(user_id: int) -> list[dict]:
    """Return all bookmarked articles for a user."""
    with get_db() as db:
        rows = (
            db.query(Bookmark, Article)
            .join(Article, Bookmark.article_id == Article.id)
            .filter(Bookmark.user_id == user_id)
            .order_by(Bookmark.created_at.desc())
            .all()
        )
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
                "bookmarked_at": b.created_at,
            }
            for b, a in rows
        ]


def get_reading_history(user_id: int) -> list[dict]:
    """Return user reading history ordered by most recent."""
    with get_db() as db:
        rows = (
            db.query(UserActivity, Article)
            .join(Article, UserActivity.article_id == Article.id)
            .filter(UserActivity.user_id == user_id, UserActivity.activity_type == "read")
            .order_by(UserActivity.timestamp.desc())
            .all()
        )
        return [
            {
                "activity_id": act.id,
                "id": a.id,
                "title": a.title,
                "description": a.description,
                "source": a.source,
                "category": a.category,
                "image_url": a.image_url,
                "reading_time": a.reading_time,
                "reading_duration": act.reading_duration,
                "timestamp": act.timestamp,
            }
            for act, a in rows
        ]
