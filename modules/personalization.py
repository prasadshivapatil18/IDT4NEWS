"""User personalization preferences and followed topics management."""
import json
from database.db import get_db
from database.models import UserPreference, FollowedTopic, UserActivity, Bookmark


def _load_list(raw: str | None) -> list[str]:
    if not raw:
        return []
    try:
        val = json.loads(raw)
        return val if isinstance(val, list) else []
    except Exception:
        return []


def get_user_preferences(user_id: int) -> dict:
    """Return user preferences dict."""
    with get_db() as db:
        prefs = db.query(UserPreference).filter(UserPreference.user_id == user_id).first()
        if not prefs:
            return {
                "preferred_categories": [],
                "blocked_sources": [],
                "hidden_categories": [],
                "dark_mode": False,
                "notifications_enabled": True,
            }
        return {
            "preferred_categories": _load_list(prefs.preferred_categories),
            "blocked_sources": _load_list(prefs.blocked_sources),
            "hidden_categories": _load_list(prefs.hidden_categories),
            "dark_mode": bool(prefs.dark_mode),
            "notifications_enabled": bool(prefs.notifications_enabled),
        }


def update_user_preferences(
    user_id: int,
    preferred_categories: list[str] | None = None,
    blocked_sources: list[str] | None = None,
    hidden_categories: list[str] | None = None,
    dark_mode: bool | None = None,
    notifications_enabled: bool | None = None,
) -> bool:
    """Update one or more user preference fields."""
    with get_db() as db:
        prefs = db.query(UserPreference).filter(UserPreference.user_id == user_id).first()
        if not prefs:
            prefs = UserPreference(user_id=user_id)
            db.add(prefs)
            db.flush()

        if preferred_categories is not None:
            prefs.preferred_categories = json.dumps(preferred_categories)
        if blocked_sources is not None:
            prefs.blocked_sources = json.dumps(blocked_sources)
        if hidden_categories is not None:
            prefs.hidden_categories = json.dumps(hidden_categories)
        if dark_mode is not None:
            prefs.dark_mode = bool(dark_mode)
        if notifications_enabled is not None:
            prefs.notifications_enabled = bool(notifications_enabled)
        return True


def get_followed_topics(user_id: int) -> list[str]:
    """Return list of topics followed by the user."""
    with get_db() as db:
        rows = db.query(FollowedTopic).filter(FollowedTopic.user_id == user_id).all()
        return [r.topic_name for r in rows]


def follow_topic(user_id: int, topic_name: str) -> bool:
    """Follow a topic if not already followed."""
    topic_name = topic_name.strip()
    if not topic_name:
        return False
    with get_db() as db:
        exists = (
            db.query(FollowedTopic)
            .filter(FollowedTopic.user_id == user_id, FollowedTopic.topic_name == topic_name)
            .first()
        )
        if not exists:
            db.add(FollowedTopic(user_id=user_id, topic_name=topic_name))
        return True


def unfollow_topic(user_id: int, topic_name: str) -> bool:
    """Remove a followed topic."""
    with get_db() as db:
        row = (
            db.query(FollowedTopic)
            .filter(FollowedTopic.user_id == user_id, FollowedTopic.topic_name == topic_name)
            .first()
        )
        if row:
            db.delete(row)
        return True


def reset_personalization_data(user_id: int) -> bool:
    """Clear user activity, bookmarks, and followed topics for a fresh start."""
    with get_db() as db:
        db.query(UserActivity).filter(UserActivity.user_id == user_id).delete()
        db.query(Bookmark).filter(Bookmark.user_id == user_id).delete()
        db.query(FollowedTopic).filter(FollowedTopic.user_id == user_id).delete()
        prefs = db.query(UserPreference).filter(UserPreference.user_id == user_id).first()
        if prefs:
            prefs.blocked_sources = json.dumps([])
            prefs.hidden_categories = json.dumps([])
        return True
