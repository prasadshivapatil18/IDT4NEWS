"""Analytics calculations using Pandas and SQLite user activity."""
import pandas as pd
from database.db import get_db
from database.models import UserActivity, Article, Bookmark, FollowedTopic


def get_user_analytics(user_id: int) -> dict:
    """Compute comprehensive user reading and engagement analytics from SQLite."""
    with get_db() as db:
        activities = (
            db.query(UserActivity, Article)
            .outerjoin(Article, UserActivity.article_id == Article.id)
            .filter(UserActivity.user_id == user_id)
            .all()
        )
        bookmark_count = db.query(Bookmark).filter(Bookmark.user_id == user_id).count()
        followed_topics = [
            ft.topic_name
            for ft in db.query(FollowedTopic).filter(FollowedTopic.user_id == user_id).all()
        ]

        records = []
        for act, art in activities:
            records.append({
                "activity_type": act.activity_type,
                "reading_duration": act.reading_duration or 0,
                "timestamp": act.timestamp,
                "category": art.category if art else "Unknown",
                "title": art.title if art else "",
                "description": art.description if art else "",
            })

    if not records:
        return {
            "total_articles_read": 0,
            "total_reading_minutes": 0.0,
            "total_bookmarks": bookmark_count,
            "likes_count": 0,
            "dislikes_count": 0,
            "engagement_rate": 0.0,
            "avg_reading_duration_sec": 0.0,
            "category_distribution": pd.DataFrame(columns=["Category", "Reads"]),
            "weekly_activity": pd.DataFrame(columns=["Date", "Articles Read"]),
            "engagement_by_category": pd.DataFrame(columns=["Category", "Engagements"]),
            "top_topics": pd.DataFrame(columns=["Topic", "Matches"]),
        }

    df = pd.DataFrame(records)
    reads_df = df[df["activity_type"] == "read"]
    likes_count = int((df["activity_type"] == "like").sum())
    dislikes_count = int((df["activity_type"] == "dislike").sum())
    total_reads = len(reads_df)
    total_reading_sec = int(reads_df["reading_duration"].sum()) if total_reads else 0
    avg_duration_sec = round(total_reading_sec / total_reads, 1) if total_reads else 0.0

    # Engagement rate = (likes + bookmarks) / max(1, total_reads)
    engagement_rate = round(((likes_count + bookmark_count) / max(1, total_reads)) * 100, 1)

    # Category distribution
    if not reads_df.empty:
        cat_dist = (
            reads_df.groupby("category")
            .size()
            .reset_index(name="Reads")
            .rename(columns={"category": "Category"})
            .sort_values("Reads", ascending=False)
        )
    else:
        cat_dist = pd.DataFrame(columns=["Category", "Reads"])

    # Weekly reading activity
    if not reads_df.empty:
        reads_copy = reads_df.copy()
        reads_copy["Date"] = pd.to_datetime(reads_copy["timestamp"]).dt.date
        weekly = (
            reads_copy.groupby("Date")
            .size()
            .reset_index(name="Articles Read")
            .sort_values("Date")
        )
    else:
        weekly = pd.DataFrame(columns=["Date", "Articles Read"])

    # Engagement by category (likes + reads)
    eng_df = df[df["activity_type"].isin(["read", "like"])]
    if not eng_df.empty:
        eng_by_cat = (
            eng_df.groupby("category")
            .size()
            .reset_index(name="Engagements")
            .rename(columns={"category": "Category"})
            .sort_values("Engagements", ascending=False)
        )
    else:
        eng_by_cat = pd.DataFrame(columns=["Category", "Engagements"])

    # Most-read topics (matching followed topics or top categories)
    topic_counts = {}
    for topic in followed_topics:
        t_low = topic.lower()
        matches = int(
            reads_df.apply(
                lambda r: t_low in f"{r['title']} {r['description']} {r['category']}".lower(),
                axis=1,
            ).sum()
        ) if not reads_df.empty else 0
        topic_counts[topic] = matches

    if topic_counts:
        top_topics = pd.DataFrame(
            [{"Topic": k, "Matches": v} for k, v in topic_counts.items()]
        ).sort_values("Matches", ascending=False)
    else:
        top_topics = cat_dist.rename(columns={"Category": "Topic", "Reads": "Matches"})

    return {
        "total_articles_read": total_reads,
        "total_reading_minutes": round(total_reading_sec / 60.0, 1),
        "total_bookmarks": bookmark_count,
        "likes_count": likes_count,
        "dislikes_count": dislikes_count,
        "engagement_rate": min(100.0, engagement_rate),
        "avg_reading_duration_sec": avg_duration_sec,
        "category_distribution": cat_dist,
        "weekly_activity": weekly,
        "engagement_by_category": eng_by_cat,
        "top_topics": top_topics,
    }
