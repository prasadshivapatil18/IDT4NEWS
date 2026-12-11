"""Unit tests for database seeding, activity tracking, and preferences."""
import uuid
from database.seed_data import seed_database
from modules.authentication import register_user
from modules.news_fetcher import get_all_articles
from modules.activity_tracker import log_activity, toggle_bookmark, is_bookmarked, get_reading_history
from modules.personalization import follow_topic, unfollow_topic, get_followed_topics, update_user_preferences, get_user_preferences


def test_database_and_interactions():
    seed_database()
    articles = get_all_articles()
    assert len(articles) >= 30

    unique_email = f"dbtest_{uuid.uuid4().hex[:8]}@example.com"
    ok, _, user = register_user("DB Tester", unique_email, "Pass1234")
    assert ok is True
    uid = user["id"]
    aid = articles[0]["id"]

    # Bookmark toggle
    assert toggle_bookmark(uid, aid) is True
    assert is_bookmarked(uid, aid) is True
    assert toggle_bookmark(uid, aid) is False

    # Reading activity
    log_activity(uid, "read", article_id=aid, reading_duration=120)
    history = get_reading_history(uid)
    assert len(history) >= 1
    assert history[0]["id"] == aid

    # Follow / unfollow topic
    assert follow_topic(uid, "SpaceX") is True
    assert "SpaceX" in get_followed_topics(uid)
    assert unfollow_topic(uid, "SpaceX") is True
    assert "SpaceX" not in get_followed_topics(uid)

    # Block source
    update_user_preferences(uid, blocked_sources=["TechCrunch"])
    prefs = get_user_preferences(uid)
    assert "TechCrunch" in prefs["blocked_sources"]
