"""User authentication, password hashing, and onboarding logic."""
import json
import re
import bcrypt
from database.db import get_db
from database.models import User, UserPreference


def hash_password(password: str) -> str:
    """Hash a plaintext password using bcrypt."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a plaintext password against a stored bcrypt hash."""
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except Exception:
        return False


def is_valid_email(email: str) -> bool:
    return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email.strip()))


def register_user(name: str, email: str, password: str) -> tuple[bool, str, dict | None]:
    """Register a new user and create default preferences."""
    name = name.strip()
    email = email.strip().lower()

    if not name or len(name) < 2:
        return False, "Name must be at least 2 characters.", None
    if not is_valid_email(email):
        return False, "Please enter a valid email address.", None
    if len(password) < 6:
        return False, "Password must be at least 6 characters.", None

    with get_db() as db:
        existing = db.query(User).filter(User.email == email).first()
        if existing:
            return False, "An account with this email already exists.", None

        user = User(
            name=name,
            email=email,
            password_hash=hash_password(password),
            onboarding_completed=False,
        )
        db.add(user)
        db.flush()

        prefs = UserPreference(
            user_id=user.id,
            preferred_categories=json.dumps([]),
            blocked_sources=json.dumps([]),
            hidden_categories=json.dumps([]),
            dark_mode=False,
            notifications_enabled=True,
        )
        db.add(prefs)
        db.flush()

        return True, "Registration successful!", {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "onboarding_completed": user.onboarding_completed,
        }


def authenticate_user(email: str, password: str) -> tuple[bool, str, dict | None]:
    """Authenticate an existing user by email and password."""
    email = email.strip().lower()
    if not email or not password:
        return False, "Email and password are required.", None

    with get_db() as db:
        user = db.query(User).filter(User.email == email).first()
        if not user or not verify_password(password, user.password_hash):
            return False, "Invalid email or password.", None

        return True, "Login successful!", {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "onboarding_completed": user.onboarding_completed,
        }


def complete_onboarding(user_id: int, selected_categories: list[str]) -> bool:
    """Save initial user interests and mark onboarding as complete."""
    with get_db() as db:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return False
        user.onboarding_completed = True

        prefs = db.query(UserPreference).filter(UserPreference.user_id == user_id).first()
        if prefs:
            prefs.preferred_categories = json.dumps(selected_categories)
        else:
            prefs = UserPreference(
                user_id=user_id,
                preferred_categories=json.dumps(selected_categories),
            )
            db.add(prefs)
        return True


def get_user_by_id(user_id: int) -> dict | None:
    """Fetch basic user profile info by ID."""
    with get_db() as db:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return None
        return {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "onboarding_completed": user.onboarding_completed,
            "created_at": user.created_at,
        }
