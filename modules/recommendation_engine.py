"""Personalized recommendation engine for NewsSphere.

Implements the weighted scoring formula:
Final Score = (0.40 * Interest Score)
            + (0.25 * Reading History Score)
            + (0.15 * Engagement Score)
            + (0.10 * Reading Duration Score)
            + (0.10 * Popularity Score)
All component scores are normalized to [0, 1].
"""
import json
from collections import Counter
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from database.db import get_db
from database.models import Article, UserPreference, UserActivity, Bookmark, FollowedTopic


def _safe_json_list(raw: str | None) -> list[str]:
    if not raw:
        return []
    try:
        data = json.loads(raw)
        return data if isinstance(data, list) else []
    except Exception:
        return []


def compute_recommendations(user_id: int, limit: int | None = None) -> list[dict]:
    """Compute personalized relevance scores for all eligible articles for a user."""
    with get_db() as db:
        prefs = db.query(UserPreference).filter(UserPreference.user_id == user_id).first()
        preferred_categories = set(_safe_json_list(prefs.preferred_categories if prefs else "[]"))
        blocked_sources = set(_safe_json_list(prefs.blocked_sources if prefs else "[]"))
        hidden_categories = set(_safe_json_list(prefs.hidden_categories if prefs else "[]"))

        followed_topics = [
            ft.topic_name.lower()
            for ft in db.query(FollowedTopic).filter(FollowedTopic.user_id == user_id).all()
        ]

        activities = db.query(UserActivity).filter(UserActivity.user_id == user_id).all()
        bookmarks = {
            b.article_id
            for b in db.query(Bookmark).filter(Bookmark.user_id == user_id).all()
        }
        articles = db.query(Article).all()

        if not articles:
            return []

        # Build user interaction maps
        read_counts = Counter()
        liked_articles = set()
        disliked_articles = set()
        duration_by_category = Counter()
        read_categories = Counter()
        read_article_ids = []

        article_map = {a.id: a for a in articles}

        for act in activities:
            if act.article_id is None or act.article_id not in article_map:
                continue
            art = article_map[act.article_id]
            if act.activity_type == "read":
                read_counts[act.article_id] += 1
                read_categories[art.category] += 1
                duration_by_category[art.category] += max(0, act.reading_duration)
                read_article_ids.append(act.article_id)
            elif act.activity_type == "like":
                liked_articles.add(act.article_id)
            elif act.activity_type == "dislike":
                disliked_articles.add(act.article_id)

        # Category engagement & duration normalization
        max_cat_reads = max(read_categories.values(), default=1)
        max_cat_duration = max(duration_by_category.values(), default=1)

        # TF-IDF content similarity against recently read / liked articles
        seed_ids = list(dict.fromkeys(list(liked_articles) + read_article_ids[-5:]))
        corpus = [f"{a.title} {a.description} {a.category}" for a in articles]
        id_to_idx = {a.id: idx for idx, a in enumerate(articles)}
        similarity_scores = np.zeros(len(articles))

        if seed_ids and len(articles) > 1:
            try:
                vectorizer = TfidfVectorizer(stop_words="english", max_features=500)
                tfidf_matrix = vectorizer.fit_transform(corpus)
                seed_indices = [id_to_idx[aid] for aid in seed_ids if aid in id_to_idx]
                if seed_indices:
                    user_profile_vec = np.asarray(tfidf_matrix[seed_indices].mean(axis=0))
                    similarity_scores = cosine_similarity(user_profile_vec, tfidf_matrix).flatten()
            except Exception:
                similarity_scores = np.zeros(len(articles))

        scored_articles = []
        for idx, art in enumerate(articles):
            if art.source in blocked_sources or art.category in hidden_categories:
                continue

            # 1. Interest Score (0.40) - selected categories + followed topics
            text_blob = f"{art.title} {art.description} {art.category}".lower()
            topic_hits = sum(1 for topic in followed_topics if topic in text_blob)
            if art.category in preferred_categories:
                interest_score = 0.85 + min(0.15, topic_hits * 0.10)
            elif topic_hits > 0:
                interest_score = min(0.90, 0.55 + topic_hits * 0.15)
            else:
                interest_score = 0.10

            # 2. Reading History Score (0.25) - category history + TF-IDF content similarity
            cat_hist_score = read_categories.get(art.category, 0) / max_cat_reads if read_categories else 0.0
            tfidf_score = float(np.clip(similarity_scores[idx], 0.0, 1.0))
            if read_categories:
                history_score = 0.5 * cat_hist_score + 0.5 * tfidf_score
            else:
                # Cold-start warm baseline from user's selected interests
                history_score = 0.65 * interest_score + 0.35 * tfidf_score

            # 3. Engagement Score (0.15) - likes, bookmarks, and dislikes
            engagement_score = 0.5
            if art.id in liked_articles:
                engagement_score += 0.35
            if art.id in bookmarks:
                engagement_score += 0.25
            if art.id in disliked_articles:
                engagement_score = 0.0
            engagement_score = float(np.clip(engagement_score, 0.0, 1.0))

            # 4. Reading Duration Score (0.10)
            duration_score = (
                duration_by_category.get(art.category, 0) / max_cat_duration
                if duration_by_category
                else 0.0
            )
            duration_score = float(np.clip(duration_score, 0.0, 1.0))

            # 5. Popularity Score (0.10)
            popularity_score = float(np.clip(art.popularity_score, 0.0, 1.0))

            final_score = (
                0.40 * interest_score
                + 0.25 * history_score
                + 0.15 * engagement_score
                + 0.10 * duration_score
                + 0.10 * popularity_score
            )

            # Penalize articles already read repeatedly so feed stays fresh
            reads = read_counts.get(art.id, 0)
            if reads >= 2:
                final_score *= 0.55
            elif reads == 1:
                final_score *= 0.85

            final_score = round(float(np.clip(final_score, 0.0, 1.0)), 4)

            scored_articles.append({
                "id": art.id,
                "title": art.title,
                "description": art.description,
                "content": art.content,
                "image_url": art.image_url,
                "source": art.source,
                "category": art.category,
                "published_at": art.published_at,
                "reading_time": art.reading_time,
                "popularity_score": art.popularity_score,
                "url": art.url,
                "relevance_score": final_score,
                "score_breakdown": {
                    "interest": round(interest_score, 2),
                    "history": round(history_score, 2),
                    "engagement": round(engagement_score, 2),
                    "duration": round(duration_score, 2),
                    "popularity": round(popularity_score, 2),
                },
                "read_count": reads,
            })

        scored_articles.sort(key=lambda x: x["relevance_score"], reverse=True)
        if limit is not None:
            return scored_articles[:limit]
        return scored_articles


def get_related_articles(article_id: int, limit: int = 3) -> list[dict]:
    """Return related articles based on category and TF-IDF similarity."""
    with get_db() as db:
        target = db.query(Article).filter(Article.id == article_id).first()
        if not target:
            return []
        others = db.query(Article).filter(Article.id != article_id).all()
        if not others:
            return []

        corpus = [f"{target.title} {target.description} {target.category}"] + [
            f"{a.title} {a.description} {a.category}" for a in others
        ]
        try:
            vec = TfidfVectorizer(stop_words="english", max_features=300)
            mat = vec.fit_transform(corpus)
            sims = cosine_similarity(mat[0:1], mat[1:]).flatten()
        except Exception:
            sims = np.zeros(len(others))

        ranked = []
        for idx, art in enumerate(others):
            cat_bonus = 0.25 if art.category == target.category else 0.0
            score = float(sims[idx]) + cat_bonus
            ranked.append((score, art))

        ranked.sort(key=lambda x: x[0], reverse=True)
        return [
            {
                "id": a.id,
                "title": a.title,
                "description": a.description,
                "source": a.source,
                "category": a.category,
                "reading_time": a.reading_time,
                "image_url": a.image_url,
            }
            for _, a in ranked[:limit]
        ]
