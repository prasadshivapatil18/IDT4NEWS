"""Trending page: Most popular articles across NewsSphere."""
import streamlit as st
from modules.news_fetcher import get_all_articles
from pages.components import render_article_card


def show(user: dict):
    user_id = user["id"]
    st.markdown("## 🔥 Trending Now")
    st.caption("Most popular stories ranked by overall engagement and popularity score.")

    articles = get_all_articles()
    trending = sorted(articles, key=lambda x: x.get("popularity_score", 0.0), reverse=True)

    for art in trending[:12]:
        render_article_card(art, user_id, key_prefix="trend")
