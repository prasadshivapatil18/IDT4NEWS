"""NewsSphere – Your Personalized News Hub (Streamlit Entry Point)."""
from pathlib import Path
import streamlit as st

from database.seed_data import seed_database, CATEGORIES
from modules.authentication import register_user, authenticate_user, complete_onboarding
from modules.personalization import get_user_preferences
from modules.notifications import get_notifications, mark_all_read
from pages import (
    home,
    personalized_feed,
    trending,
    categories,
    topics,
    bookmarks,
    history,
    analytics,
    personalization_impact,
    settings,
)
from pages.components import render_article_reader

st.set_page_config(
    page_title="NewsSphere – Personalized News Hub",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize & seed database once
seed_database()


def load_css(dark_mode: bool = False):
    css_path = Path(__file__).parent / "assets" / "styles.css"
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)
    if dark_mode:
        st.markdown(
            """
            <style>
            .stApp { background-color: #0b1120; color: #e2e8f0; }
            .ns-card { background-color: #111827; border-color: #1f2937; }
            </style>
            """,
            unsafe_allow_html=True,
        )


def render_auth_screen():
    load_css(False)
    st.markdown(
        """
        <div class="ns-header">
            <div>
                <div class="ns-brand">🌐 NewsSphere</div>
                <div class="ns-subtitle">Your Personalized AI-Powered News Hub</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_left, col_mid, col_right = st.columns([1, 2, 1])
    with col_mid:
        tab_login, tab_reg = st.tabs(["🔐 Login", "📝 Register"])

        with tab_login:
            with st.form("login_form"):
                email = st.text_input("Email", placeholder="demo@newssphere.app")
                password = st.text_input("Password", type="password", placeholder="••••••••")
                submitted = st.form_submit_button("Sign In", use_container_width=True)
                if submitted:
                    ok, msg, user = authenticate_user(email, password)
                    if ok:
                        st.session_state["user"] = user
                        st.session_state["active_article_id"] = None
                        st.rerun()
                    else:
                        st.error(msg)

            st.markdown("---")
            st.caption("Want to try immediately? Use the pre-populated Demo Account:")
            if st.button("🚀 One-Click Demo Login (Alex Rivera)", use_container_width=True):
                ok, msg, user = authenticate_user("demo@newssphere.app", "Demo@1234")
                if ok:
                    st.session_state["user"] = user
                    st.session_state["active_article_id"] = None
                    st.rerun()
                else:
                    st.error(msg)

        with tab_reg:
            with st.form("register_form"):
                name = st.text_input("Full Name")
                reg_email = st.text_input("Email Address")
                reg_pw = st.text_input("Password (min 6 chars)", type="password")
                reg_sub = st.form_submit_button("Create Account", use_container_width=True)
                if reg_sub:
                    ok, msg, user = register_user(name, reg_email, reg_pw)
                    if ok:
                        st.session_state["user"] = user
                        st.session_state["active_article_id"] = None
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)


def render_onboarding(user: dict):
    load_css(False)
    st.markdown("## 🎯 Welcome to NewsSphere!")
    st.write(f"Hi **{user['name']}**, select your favorite topics to personalize your news feed:")

    selected = st.multiselect(
        "Choose at least 2 interests",
        options=CATEGORIES,
        default=["Technology", "Artificial Intelligence", "Science"],
    )
    if st.button("Continue to My Feed ➡️", type="primary"):
        if not selected:
            st.warning("Please select at least one category.")
        else:
            complete_onboarding(user["id"], selected)
            user["onboarding_completed"] = True
            st.session_state["user"] = user
            st.rerun()


def main():
    user = st.session_state.get("user")
    if not user:
        render_auth_screen()
        return

    if not user.get("onboarding_completed"):
        render_onboarding(user)
        return

    prefs = get_user_preferences(user["id"])
    load_css(prefs.get("dark_mode", False))

    # Top Header
    unread = get_notifications(user["id"], unread_only=True)
    h1, h2, h3 = st.columns([4, 1.5, 1.5])
    with h1:
        st.markdown(
            """
            <div style="display:flex;align-items:center;gap:10px;">
                <span style="font-size:1.6rem;font-weight:700;">🌐 NewsSphere</span>
                <span style="font-size:0.85rem;color:#64748b;">Personalized News Hub</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with h2:
        with st.popover(f"🔔 Alerts ({len(unread)})", use_container_width=True):
            all_notifs = get_notifications(user["id"])
            if not all_notifs:
                st.write("No notifications.")
            else:
                for n in all_notifs[:5]:
                    prefix = "🔵 " if not n["is_read"] else "⚪ "
                    st.write(f"{prefix}{n['message']}")
                if unread and st.button("Mark all as read"):
                    mark_all_read(user["id"])
                    st.rerun()
    with h3:
        st.markdown(f"<div style='text-align:right;padding-top:6px;'>👤 <b>{user['name']}</b></div>", unsafe_allow_html=True)

    st.markdown("---")

    # Sidebar Navigation
    with st.sidebar:
        st.markdown("### 🧭 Navigation")
        nav = st.radio(
            "Go to",
            [
                "Home",
                "For You",
                "Trending",
                "Explore Categories",
                "Following Topics",
                "Bookmarks",
                "Reading History",
                "Analytics",
                "Personalization Impact",
                "Settings",
            ],
            label_visibility="collapsed",
        )
        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.clear()
            st.rerun()

    # Check if an article is currently open
    active_article_id = st.session_state.get("active_article_id")
    if active_article_id is not None:
        render_article_reader(active_article_id, user["id"])
        return

    # Route to selected page
    page_map = {
        "Home": home.show,
        "For You": personalized_feed.show,
        "Trending": trending.show,
        "Explore Categories": categories.show,
        "Following Topics": topics.show,
        "Bookmarks": bookmarks.show,
        "Reading History": history.show,
        "Analytics": analytics.show,
        "Personalization Impact": personalization_impact.show,
        "Settings": settings.show,
    }
    page_map[nav](user)


if __name__ == "__main__":
    main()
