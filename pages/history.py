"""Reading History page."""
import streamlit as st
from modules.activity_tracker import get_reading_history


def show(user: dict):
    user_id = user["id"]
    st.markdown("## 🕒 Reading History")
    history = get_reading_history(user_id)
    if not history:
        st.info("Your reading history is empty. Open and read articles to track your activity.")
        return

    for item in history:
        with st.container(border=True):
            c1, c2 = st.columns([4, 1])
            with c1:
                st.markdown(f"**{item['title']}**")
                ts = item["timestamp"].strftime("%b %d, %Y %H:%M") if hasattr(item["timestamp"], "strftime") else str(item["timestamp"])
                st.caption(f"{item['category']} • {item['source']} • Read on {ts} ({item['reading_duration']}s)")
            with c2:
                if st.button("Read Again", key=f"hist_{item['activity_id']}", use_container_width=True):
                    st.session_state["active_article_id"] = item["id"]
                    st.rerun()
