"""Home page: Top headlines, search & filter, and quick personalized highlights."""
import streamlit as st
from database.seed_data import CATEGORIES
from modules.news_fetcher import get_all_articles, get_distinct_sources, is_demo_mode, fetch_live_news
from modules.recommendation_engine import compute_recommendations
from modules.search import filter_and_sort_articles
from modules.activity_tracker import log_activity
from pages.components import render_article_card


def show(user: dict):
    user_id = user["id"]
    st.markdown("## 🏠 Home — Top Headlines")

    if is_demo_mode():
        st.info("Running in **Demo Mode** with curated sample articles. Add `GNEWS_API_KEY` or `NEWSAPI_KEY` in `.env` for live news.")
    else:
        if st.button("🔄 Refresh Live News"):
            ok, msg = fetch_live_news()
            st.toast(msg)
            st.rerun()

    # Search & Filter Bar
    with st.expander("🔍 Search & Filter Articles", expanded=True):
        c1, c2, c3, c4 = st.columns([2, 1.2, 1.2, 1.2])
        with c1:
            query = st.text_input("Search keywords", placeholder="e.g., AI, SpaceX, Cricket, EV...")
        with c2:
            category = st.selectbox("Category", ["All"] + CATEGORIES)
        with c3:
            source = st.selectbox("Source", ["All"] + get_distinct_sources())
        with c4:
            sort_by = st.selectbox("Sort by", ["Relevance", "Latest", "Popularity"])

        date_filter = st.radio(
            "Publication Date",
            ["All Time", "Last 24 Hours", "Last 7 Days"],
            horizontal=True,
        )

    if query.strip():
        log_activity(user_id, "search", search_query=query.strip())

    recs = compute_recommendations(user_id)
    if not recs:
        recs = get_all_articles()

    filtered = filter_and_sort_articles(
        recs,
        query=query,
        category=category,
        source=source,
        date_filter=date_filter,
        sort_by=sort_by,
    )

    st.markdown(f"Showing **{len(filtered)}** articles")
    for art in filtered[:12]:
        render_article_card(art, user_id, key_prefix="home")
