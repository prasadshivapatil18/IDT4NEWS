"""Bookmarks page: Saved articles for later reading."""
import streamlit as st
from modules.activity_tracker import get_bookmarked_articles
from pages.components import render_article_card


def show(user: dict):
    user_id = user["id"]
    st.markdown("## 🔖 Bookmarks")
    saved = get_bookmarked_articles(user_id)
    if not saved:
        st.info("You have no bookmarked articles yet. Click 'Save' on any article to bookmark it.")
        return

    st.markdown(f"**{len(saved)}** saved articles")
    for art in saved:
        render_article_card(art, user_id, key_prefix="bm")
