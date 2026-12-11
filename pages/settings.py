"""User Settings page: Interests, blocked sources, dark mode, and reset."""
import streamlit as st
from database.seed_data import CATEGORIES
from modules.news_fetcher import get_distinct_sources
from modules.personalization import (
    get_user_preferences,
    update_user_preferences,
    reset_personalization_data,
)


def show(user: dict):
    user_id = user["id"]
    st.markdown("## ⚙️ Settings & Preferences")

    prefs = get_user_preferences(user_id)
    sources = get_distinct_sources()

    with st.form("settings_form"):
        st.subheader("Interests & Categories")
        preferred_cats = st.multiselect(
            "Preferred Categories (40% weight in recommendations)",
            options=CATEGORIES,
            default=[c for c in prefs["preferred_categories"] if c in CATEGORIES],
        )
        hidden_cats = st.multiselect(
            "Hide Unwanted Categories",
            options=CATEGORIES,
            default=[c for c in prefs["hidden_categories"] if c in CATEGORIES],
        )

        st.subheader("Sources & Appearance")
        blocked_sources = st.multiselect(
            "Block News Sources",
            options=sources,
            default=[s for s in prefs["blocked_sources"] if s in sources],
        )
        dark_mode = st.toggle("🌙 Enable Dark Mode", value=prefs["dark_mode"])
        notifications_enabled = st.toggle("🔔 Enable In-App Notifications", value=prefs["notifications_enabled"])

        submitted = st.form_submit_button("💾 Save Preferences", use_container_width=True)
        if submitted:
            update_user_preferences(
                user_id=user_id,
                preferred_categories=preferred_cats,
                hidden_categories=hidden_cats,
                blocked_sources=blocked_sources,
                dark_mode=dark_mode,
                notifications_enabled=notifications_enabled,
            )
            st.success("Preferences saved! Your personalized feed has been updated.")
            st.rerun()

    st.markdown("---")
    st.subheader("Danger Zone")
    if st.button("🗑️ Reset Personalization Data", type="secondary"):
        reset_personalization_data(user_id)
        st.warning("Your reading history, bookmarks, and followed topics have been reset.")
        st.rerun()
