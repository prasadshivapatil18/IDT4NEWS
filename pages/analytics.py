"""Analytics Dashboard page using Plotly and Pandas."""
import streamlit as st
import plotly.express as px
from modules.analytics import get_user_analytics


def show(user: dict):
    user_id = user["id"]
    st.markdown("## 📊 Analytics Dashboard")
    st.caption("Real-time reading & engagement metrics computed from your SQLite activity.")

    data = get_user_analytics(user_id)

    # KPI Cards
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Articles Read", data["total_articles_read"])
    k2.metric("Reading Time (min)", data["total_reading_minutes"])
    k3.metric("Bookmarks", data["total_bookmarks"])
    k4.metric("Engagement Rate", f"{data['engagement_rate']}%")

    k5, k6, k7 = st.columns(3)
    k5.metric("👍 Likes", data["likes_count"])
    k6.metric("👎 Dislikes", data["dislikes_count"])
    k7.metric("Avg Duration (sec)", data["avg_reading_duration_sec"])

    st.markdown("---")
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Reading Distribution by Category")
        if not data["category_distribution"].empty:
            fig_pie = px.pie(
                data["category_distribution"],
                names="Category",
                values="Reads",
                hole=0.4,
            )
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.info("Read articles to see category distribution.")

    with c2:
        st.subheader("Most-Read Topics")
        if not data["top_topics"].empty:
            fig_bar = px.bar(
                data["top_topics"],
                x="Topic",
                y="Matches",
                color="Matches",
                color_continuous_scale="Blues",
            )
            st.plotly_chart(fig_bar, use_container_width=True)
        else:
            st.info("Follow topics and read articles to populate this chart.")

    c3, c4 = st.columns(2)
    with c3:
        st.subheader("Weekly Reading Activity")
        if not data["weekly_activity"].empty:
            fig_line = px.line(
                data["weekly_activity"],
                x="Date",
                y="Articles Read",
                markers=True,
            )
            st.plotly_chart(fig_line, use_container_width=True)
        else:
            st.info("No reading activity recorded yet.")

    with c4:
        st.subheader("Engagement by Category")
        if not data["engagement_by_category"].empty:
            fig_eng = px.bar(
                data["engagement_by_category"],
                x="Category",
                y="Engagements",
                color="Category",
            )
            st.plotly_chart(fig_eng, use_container_width=True)
        else:
            st.info("Engage with articles to see category engagement.")
