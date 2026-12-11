"""In-app notifications management."""
from database.db import get_db
from database.models import Notification


def get_notifications(user_id: int, unread_only: bool = False) -> list[dict]:
    """Return user notifications ordered by newest first."""
    with get_db() as db:
        q = db.query(Notification).filter(Notification.user_id == user_id)
        if unread_only:
            q = q.filter(Notification.is_read == False)  # noqa: E712
        rows = q.order_by(Notification.created_at.desc()).all()
        return [
            {
                "id": n.id,
                "message": n.message,
                "created_at": n.created_at,
                "is_read": n.is_read,
            }
            for n in rows
        ]


def mark_all_read(user_id: int) -> None:
    """Mark all notifications as read for a user."""
    with get_db() as db:
        db.query(Notification).filter(
            Notification.user_id == user_id, Notification.is_read == False  # noqa: E712
        ).update({"is_read": True})


def create_notification(user_id: int, message: str) -> None:
    """Create a new notification for a user."""
    with get_db() as db:
        db.add(Notification(user_id=user_id, message=message, is_read=False))
