# 🌐 NewsSphere – Your Personalized News Hub

**NewsSphere** is a Python-based personalized news aggregator built with **Streamlit**, **SQLAlchemy (SQLite)**, **Scikit-learn**, **Pandas**, and **Plotly**. It learns from user interests, reading history, reading duration, likes/dislikes, bookmarks, and followed topics to deliver a dynamically ranked news feed.

---

## ✨ Key Features

- **User Authentication & Onboarding**: Secure registration and login with `bcrypt` password hashing, session management, and first-login interest selection.
- **Weighted Recommendation Engine**:
  `Final Score = (0.40 × Interest) + (0.25 × Reading History) + (0.15 × Engagement) + (0.10 × Reading Duration) + (0.10 × Popularity)`
  Uses TF-IDF + cosine similarity (`scikit-learn`) and penalizes repeatedly read articles.
- **Multi-Section Personalized Feed**: *Recommended For You*, *Based on Your Interests*, *Because You Read This*, *Trending in Your Topics*, and *Latest & Continue Reading*.
- **Full Article Reader**: Tracks reading duration, supports Like/Dislike, Bookmarking, Share link, and Related Articles.
- **Search & Content Filtering**: Keyword search, category/source/date filters, sorting (Relevance, Latest, Popularity), and source blocking.
- **Topic Tracking & Notifications**: Follow/unfollow topics with in-app alerts.
- **Analytics Dashboard**: Interactive Plotly charts (category pie chart, top topics bar chart, weekly reading activity line chart, engagement by category) and KPIs from SQLite.
- **Personalization Impact (Case Study)**: Side-by-side comparison of a Simulated Generic Feed vs. Actual Personalized Feed metrics.
- **Automatic Demo Mode**: Works out-of-the-box with 32 realistic sample articles across 12 categories—no external API key required.

---

## 🛠️ Technology Stack

- **Language**: Python 3.11+
- **Frontend**: Streamlit + Custom CSS (`assets/styles.css`)
- **Database & ORM**: SQLite + SQLAlchemy
- **ML & Data**: Scikit-learn, Pandas, NumPy
- **Visualization**: Plotly
- **Auth**: `bcrypt`
- **API Integration**: Python `requests` (GNews / NewsAPI optional)

---

## 🚀 Installation & Setup

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment variables (optional)**:
   Copy `.env.example` to `.env` if you want to add `GNEWS_API_KEY` or `NEWSAPI_KEY`. Without API keys, NewsSphere automatically runs in **Demo Mode**.

3. **Run the application**:
   ```bash
   streamlit run app.py
   ```

4. **Run unit tests**:
   ```bash
   python -m pytest -v
   ```

---

## 🔑 Demo Login Credentials

- **Email**: `demo@newssphere.app`
- **Password**: `Demo@1234`

You can also click **"One-Click Demo Login (Alex Rivera)"** directly on the login screen.
