"""Following Topics page: Follow/unfollow topics and view matching articles."""
import streamlit as st
from modules.personalization import get_followed_topics, follow_topic, unfollow_topic
from modules.news_fetcher import get_all_articles
from modules.notifications import create_notification
from pages.components import render_article_card

SUGGESTED_TOPICS = [
    "Artificial Intelligence",
    "Machine Learning",
    "SpaceX",
    "Cricket",
    "Electric Vehicles",
    "Cybersecurity",
    "Indian Startups",
    "Quantum",
    "Climate Tech",
]


def show(user: dict):
    user_id = user["id"]
    st.markdown("## 🏷️ Following Topics")

    col1, col2 = st.columns([2, 1])
    with col1:
        new_topic = st.text_input("Follow a custom topic", placeholder="e.g., SpaceX, Cricket, Quantum...")
    with col2:
        st.write("")
        st.write("")
        if st.button("➕ Follow Topic", use_container_width=True):
            if new_topic.strip():
                follow_topic(user_id, new_topic.strip())
                create_notification(user_id, f"You are now following topic: {new_topic.strip()}")
                st.success(f"Followed '{new_topic.strip()}'")
                st.rerun()

    st.markdown("**Quick Suggestions:**")
    followed = get_followed_topics(user_id)
    s_cols = st.columns(5)
    for idx, topic in enumerate(SUGGESTED_TOPICS):
        with s_cols[idx % 5]:
            if topic in followed:
                if st.button(f"✓ {topic}", key=f"unfollow_{topic}", use_container_width=True):
                    unfollow_topic(user_id, topic)
                    st.rerun()
            else:
                if st.button(f"+ {topic}", key=f"follow_{topic}", use_container_width=True):
                    follow_topic(user_id, topic)
                    create_notification(user_id, f"Topic alert enabled for: {topic}")
                    st.rerun()

    st.markdown("---")
    st.subheader(f"Your Followed Topics ({len(followed)})")
    if not followed:
        st.info("You haven't followed any topics yet. Add one above!")
        return

    articles = get_all_articles()
    matched = [
        a
        for a in articles
        if any(t.lower() in f"{a['title']} {a['description']} {a['category']}".lower() for t in followed)
    ]
    st.markdown(f"Found **{len(matched)}** articles matching your topics:")
    for art in matched:
        render_article_card(art, user_id, key_prefix="topic")
