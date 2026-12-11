"""Unit tests for authentication and onboarding."""
import uuid
from database.seed_data import seed_database
from modules.authentication import register_user, authenticate_user, complete_onboarding


def test_register_and_login():
    seed_database()
    unique_email = f"test_{uuid.uuid4().hex[:8]}@example.com"
    ok, msg, user = register_user("Test User", unique_email, "Secret123")
    assert ok is True
    assert user is not None
    assert user["email"] == unique_email
    assert user["onboarding_completed"] is False

    # Login with correct password
    ok_login, _, logged_user = authenticate_user(unique_email, "Secret123")
    assert ok_login is True
    assert logged_user["id"] == user["id"]

    # Login with wrong password
    ok_bad, _, _ = authenticate_user(unique_email, "WrongPass")
    assert ok_bad is False

    # Complete onboarding
    assert complete_onboarding(user["id"], ["Technology", "Science"]) is True
