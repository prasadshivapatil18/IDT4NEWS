"""SQLAlchemy ORM models for NewsSphere."""
from datetime import datetime, timezone
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Float,
    Boolean,
    DateTime,
    ForeignKey,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship
from database.db import Base


def utcnow():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    onboarding_completed = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)

    preferences = relationship(
        "UserPreference", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    activities = relationship(
        "UserActivity", back_populates="user", cascade="all, delete-orphan"
    )
    bookmarks = relationship(
        "Bookmark", back_populates="user", cascade="all, delete-orphan"
    )
    followed_topics = relationship(
        "FollowedTopic", back_populates="user", cascade="all, delete-orphan"
    )
    notifications = relationship(
        "Notification", back_populates="user", cascade="all, delete-orphan"
    )


class UserPreference(Base):
    __tablename__ = "user_preferences"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    preferred_categories = Column(Text, default="[]", nullable=False)  # JSON list
    blocked_sources = Column(Text, default="[]", nullable=False)  # JSON list
    hidden_categories = Column(Text, default="[]", nullable=False)  # JSON list
    dark_mode = Column(Boolean, default=False, nullable=False)
    notifications_enabled = Column(Boolean, default=True, nullable=False)

    user = relationship("User", back_populates="preferences")


class Article(Base):
    __tablename__ = "articles"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), nullable=False, index=True)
    description = Column(Text, nullable=False)
    content = Column(Text, nullable=False)
    image_url = Column(String(1000), nullable=True)
    source = Column(String(150), nullable=False, index=True)
    category = Column(String(100), nullable=False, index=True)
    published_at = Column(DateTime, default=utcnow, nullable=False, index=True)
    reading_time = Column(Integer, default=3, nullable=False)  # minutes
    popularity_score = Column(Float, default=0.5, nullable=False)
    url = Column(String(1000), nullable=True)

    activities = relationship(
        "UserActivity", back_populates="article", cascade="all, delete-orphan"
    )
    bookmarks = relationship(
        "Bookmark", back_populates="article", cascade="all, delete-orphan"
    )


class UserActivity(Base):
    __tablename__ = "user_activity"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    article_id = Column(Integer, ForeignKey("articles.id", ondelete="CASCADE"), nullable=True, index=True)
    activity_type = Column(String(50), nullable=False, index=True)  # read, like, dislike, search, click
    reading_duration = Column(Integer, default=0, nullable=False)  # seconds
    search_query = Column(String(255), nullable=True)
    timestamp = Column(DateTime, default=utcnow, nullable=False, index=True)

    user = relationship("User", back_populates="activities")
    article = relationship("Article", back_populates="activities")


class Bookmark(Base):
    __tablename__ = "bookmarks"
    __table_args__ = (UniqueConstraint("user_id", "article_id", name="uq_user_article_bookmark"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    article_id = Column(Integer, ForeignKey("articles.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime, default=utcnow, nullable=False)

    user = relationship("User", back_populates="bookmarks")
    article = relationship("Article", back_populates="bookmarks")


class FollowedTopic(Base):
    __tablename__ = "followed_topics"
    __table_args__ = (UniqueConstraint("user_id", "topic_name", name="uq_user_topic"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    topic_name = Column(String(150), nullable=False)

    user = relationship("User", back_populates="followed_topics")


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    message = Column(Text, nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)
    is_read = Column(Boolean, default=False, nullable=False)

    user = relationship("User", back_populates="notifications")
