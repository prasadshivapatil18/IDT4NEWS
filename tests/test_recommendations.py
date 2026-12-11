"""Unit tests for the personalized recommendation engine."""
import uuid
from database.seed_data import seed_database
from modules.authentication import register_user, complete_onboarding
from modules.recommendation_engine import compute_recommendations
from modules.activity_tracker import log_activity
from modules.personalization import update_user_preferences


def test_recommendation_scoring_and_blocking():
    seed_database()
    unique_email = f"rec_{uuid.uuid4().hex[:8]}@example.com"
    ok, _, user = register_user("Rec Tester", unique_email, "Pass1234")
    assert ok is True
    uid = user["id"]

    complete_onboarding(uid, ["Artificial Intelligence", "Science"])
    recs = compute_recommendations(uid)
    assert len(recs) > 0
    # Scores normalized between 0 and 1 and sorted descending
    scores = [r["relevance_score"] for r in recs]
    assert all(0.0 <= s <= 1.0 for s in scores)
    assert scores == sorted(scores, reverse=True)

    # Like an article and verify recommendations still compute cleanly
    top_id = recs[0]["id"]
    log_activity(uid, "like", article_id=top_id)
    updated_recs = compute_recommendations(uid)
    assert len(updated_recs) > 0

    # Block a source and verify it is excluded
    blocked_src = recs[0]["source"]
    update_user_preferences(uid, blocked_sources=[blocked_src])
    filtered_recs = compute_recommendations(uid)
    assert all(r["source"] != blocked_src for r in filtered_recs)
