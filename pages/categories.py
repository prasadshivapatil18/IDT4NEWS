"""Explore Categories page."""
import streamlit as st
from database.seed_data import CATEGORIES
from modules.news_fetcher import get_all_articles
from pages.components import render_article_card


def show(user: dict):
    user_id = user["id"]
    st.markdown("## 🗂️ Explore Categories")

    selected = st.selectbox("Choose a category", CATEGORIES)
    articles = [a for a in get_all_articles() if a["category"] == selected]

    st.markdown(f"**{len(articles)}** articles in **{selected}**")
    for art in articles:
        render_article_card(art, user_id, key_prefix="cat")
