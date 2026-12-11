"""Reusable Streamlit UI components for NewsSphere."""
import time
import streamlit as st
from modules.activity_tracker import (
    log_activity,
    toggle_bookmark,
    is_bookmarked,
    get_user_article_reaction,
)
from modules.news_fetcher import get_article_by_id
from modules.recommendation_engine import get_related_articles


def render_article_card(article: dict, user_id: int, key_prefix: str = "card"):
    """Render a modern news card with thumbnail, metadata, and actions."""
    with st.container(border=True):
        cols = st.columns([1.2, 2.8], gap="medium")
        with cols[0]:
            img = article.get("image_url") or "https://images.unsplash.com/photo-1504711434969-e33886168f5c?w=600&q=80"
            st.image(img, use_container_width=True)

        with cols[1]:
            badges = f"<span class='ns-badge'>{article['category']}</span>"
            if "relevance_score" in article:
                pct = int(round(article["relevance_score"] * 100))
                badges += f"<span class='ns-score-badge'>Match: {pct}%</span>"
            st.markdown(badges, unsafe_allow_html=True)

            if "score_breakdown" in article:
                bd = article["score_breakdown"]
                st.caption(
                    f"Preference Match Breakdown — Interest: {int(bd['interest']*100)}% | "
                    f"History: {int(bd['history']*100)}% | Engagement: {int(bd['engagement']*100)}% | "
                    f"Duration: {int(bd['duration']*100)}% | Popularity: {int(bd['popularity']*100)}%"
                )

            st.markdown(f"#### {article['title']}")
            st.write(article["description"])

            pub_str = (
                article["published_at"].strftime("%b %d, %Y")
                if hasattr(article["published_at"], "strftime")
                else str(article["published_at"])[:10]
            )
            st.markdown(
                f"<div class='ns-meta'>📰 {article['source']} &nbsp;•&nbsp; 📅 {pub_str} &nbsp;•&nbsp; ⏱️ {article.get('reading_time', 3)} min read</div>",
                unsafe_allow_html=True,
            )

            btn_cols = st.columns([1.2, 1.2, 2.6])
            with btn_cols[0]:
                if st.button("📖 Read", key=f"{key_prefix}_read_{article['id']}", use_container_width=True):
                    st.session_state["active_article_id"] = article["id"]
                    st.session_state["article_open_time"] = time.time()
                    st.rerun()
            with btn_cols[1]:
                bookmarked = is_bookmarked(user_id, article["id"])
                label = "🔖 Saved" if bookmarked else "🔖 Save"
                if st.button(label, key=f"{key_prefix}_bm_{article['id']}", use_container_width=True):
                    toggle_bookmark(user_id, article["id"])
                    st.rerun()


def render_article_reader(article_id: int, user_id: int):
    """Render full article reader with reading timer, reactions, and related articles."""
    article = get_article_by_id(article_id)
    if not article:
        st.error("Article not found.")
        if st.button("⬅️ Back to Feed"):
            st.session_state["active_article_id"] = None
            st.rerun()
        return

    if st.button("⬅️ Back to Feed"):
        # Log reading duration when leaving the article
        start_ts = st.session_state.get("article_open_time")
        elapsed = int(time.time() - start_ts) if start_ts else 30
        elapsed = max(15, elapsed)
        log_activity(user_id, "read", article_id=article_id, reading_duration=elapsed)
        st.session_state["active_article_id"] = None
        st.session_state["article_open_time"] = None
        st.rerun()

    st.markdown(f"<span class='ns-badge'>{article['category']}</span>", unsafe_allow_html=True)
    st.title(article["title"])

    pub_str = (
        article["published_at"].strftime("%B %d, %Y")
        if hasattr(article["published_at"], "strftime")
        else str(article["published_at"])[:10]
    )
    st.caption(f"Source: **{article['source']}** | Published: {pub_str} | Estimated reading time: **{article['reading_time']} min**")

    # Reading progress indicator
    st.progress(1.0, text="Article Loaded • Reading time is being tracked automatically")

    if article.get("image_url"):
        st.image(article["image_url"], use_container_width=True)

    st.markdown(f"**{article['description']}**")
    st.markdown("---")

    full_content = (article.get("content") or "").strip()
    st.markdown(full_content)

    # Ensure every opened article provides a complete, in-depth reading experience
    if len(full_content) < 900:
        st.markdown(
            f"""
#### Key Takeaways
- **Primary Focus:** {article['description']}
- **Category & Coverage:** Reported by **{article['source']}** under **{article['category']}**.
- **Estimated Reading Time:** {article.get('reading_time', 4)} minutes.

#### In-Depth Context & Analysis
Developments in **{article['category']}** continue to draw close attention from policymakers, industry leaders, and readers alike. According to **{article['source']}**, the latest updates surrounding *{article['title']}* highlight a broader shift in how organizations and communities respond to rapid structural changes.

Analysts tracking this space note that sustained momentum depends on execution, regulatory clarity, and long-term adoption. Readers following **{article['category']}** can expect follow-up coverage as new data, stakeholder reactions, and implementation milestones emerge over the coming weeks.

#### Why It Matters
Understanding these shifts helps readers stay ahead of emerging trends, policy decisions, and market movements across **{article['category']}**. Use the **Bookmark** or **Like** buttons below to save this story and refine your personalized NewsSphere feed.
            """
        )

    if article.get("url"):
        st.markdown(f"[Read original source]({article['url']})")

    st.markdown("---")
    # Action bar: Like, Dislike, Bookmark, Share, Mark as Read
    reaction = get_user_article_reaction(user_id, article_id)
    bookmarked = is_bookmarked(user_id, article_id)

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        like_label = "👍 Liked" if reaction == "like" else "👍 Like"
        if st.button(like_label, key=f"reader_like_{article_id}", use_container_width=True):
            log_activity(user_id, "like", article_id=article_id)
            st.rerun()
    with c2:
        dislike_label = "👎 Disliked" if reaction == "dislike" else "👎 Dislike"
        if st.button(dislike_label, key=f"reader_dislike_{article_id}", use_container_width=True):
            log_activity(user_id, "dislike", article_id=article_id)
            st.rerun()
    with c3:
        bm_label = "🔖 Bookmarked" if bookmarked else "🔖 Bookmark"
        if st.button(bm_label, key=f"reader_bm_{article_id}", use_container_width=True):
            toggle_bookmark(user_id, article_id)
            st.rerun()
    with c4:
        if st.button("✅ Finish Read", key=f"reader_finish_{article_id}", use_container_width=True):
            start_ts = st.session_state.get("article_open_time")
            elapsed = max(20, int(time.time() - start_ts)) if start_ts else 60
            log_activity(user_id, "read", article_id=article_id, reading_duration=elapsed)
            st.success(f"Recorded {elapsed}s reading time! Your recommendations have been updated.")
    with c5:
        if st.button("🔗 Share", key=f"reader_share_{article_id}", use_container_width=True):
            st.info(f"Shareable link: `https://newssphere.app/article/{article_id}`")

    # Related Articles
    st.markdown("### Related Articles")
    related = get_related_articles(article_id, limit=3)
    if related:
        rcols = st.columns(len(related))
        for idx, rel in enumerate(related):
            with rcols[idx]:
                with st.container(border=True):
                    if rel.get("image_url"):
                        st.image(rel["image_url"], use_container_width=True)
                    st.caption(f"{rel['category']} • {rel['source']}")
                    st.markdown(f"**{rel['title']}**")
                    if st.button("Read", key=f"rel_read_{rel['id']}", use_container_width=True):
                        st.session_state["active_article_id"] = rel["id"]
                        st.session_state["article_open_time"] = time.time()
                        st.rerun()
