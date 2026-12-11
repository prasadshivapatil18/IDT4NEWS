"""For You page: Multi-section personalized news feed."""
import streamlit as st
from modules.recommendation_engine import compute_recommendations, get_related_articles
from modules.personalization import get_user_preferences, get_followed_topics
from modules.activity_tracker import get_reading_history
from pages.components import render_article_card


def show(user: dict):
    user_id = user["id"]
    st.markdown("## ✨ For You — Personalized News Feed")
    st.caption(
        "Ranked using: **40% Interests** + **25% Reading History** + **15% Engagement** + **10% Reading Duration** + **10% Popularity**"
    )

    recs = compute_recommendations(user_id)
    if not recs:
        st.warning("No articles available matching your current filters.")
        return

    prefs = get_user_preferences(user_id)
    preferred_cats = set(prefs.get("preferred_categories", []))
    followed_topics = [t.lower() for t in get_followed_topics(user_id)]
    history = get_reading_history(user_id)

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🎯 Recommended For You",
        "💡 Based on Your Interests",
        "🔗 Because You Read This",
        "🔥 Trending in Your Topics",
        "🕒 Latest & Continue Reading",
    ])

    with tab1:
        st.subheader("Top Personalized Picks")
        for art in recs[:8]:
            render_article_card(art, user_id, key_prefix="fy_rec")

    with tab2:
        st.subheader("Based on Your Selected Interests")
        interest_arts = [a for a in recs if a["category"] in preferred_cats]
        if interest_arts:
            for art in interest_arts[:8]:
                render_article_card(art, user_id, key_prefix="fy_int")
        else:
            st.info("Select interests in Settings to see tailored articles here.")

    with tab3:
        if history:
            last_read = history[0]
            st.subheader(f"Because You Read: *{last_read['title']}*")
            related = get_related_articles(last_read["id"], limit=4)
            for art in related:
                render_article_card(art, user_id, key_prefix="fy_rel")
        else:
            st.info("Read an article first to unlock 'Because You Read This' recommendations.")

    with tab4:
        st.subheader("Trending in Your Followed Topics")
        if followed_topics:
            topic_arts = [
                a
                for a in recs
                if any(
                    t in f"{a['title']} {a['description']} {a['category']}".lower()
                    for t in followed_topics
                )
            ]
            if topic_arts:
                for art in sorted(topic_arts, key=lambda x: x["popularity_score"], reverse=True)[:8]:
                    render_article_card(art, user_id, key_prefix="fy_top")
            else:
                st.info("No articles matched your followed topics yet.")
        else:
            st.info("Follow topics in the 'Following Topics' page to see topic-specific trends.")

    with tab5:
        if history:
            st.subheader("Continue Reading / Recently Viewed")
            for h in history[:3]:
                st.markdown(f"- **{h['title']}** ({h['category']}) — read for {h['reading_duration']}s")
        st.subheader("Latest News")
        latest = sorted(recs, key=lambda x: x["published_at"], reverse=True)[:6]
        for art in latest:
            render_article_card(art, user_id, key_prefix="fy_lat")
