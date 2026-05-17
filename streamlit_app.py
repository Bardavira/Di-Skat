import base64
import json
import pathlib
import sys
from datetime import datetime, timedelta, timezone

import psycopg2
import streamlit as st
import plotly.graph_objects as go

# --- reuse backend pure functions ---
sys.path.insert(0, str(pathlib.Path(__file__).parent / "backend"))
from app.analytics.metrics import (
    avg_points, blunder_counts, overall_win_rate, win_rate_by_trump, win_rate_trend,
)
from app.domain.game import Game as DomainGame

# --- constants ---
DB_URL  = "postgresql://postgres:postgres@localhost:5432/thisskat"
SUCCESS = "#18BC9C"
ALERT   = "#E67E22"
PRIMARY = "#2C3E50"
MUTED   = "#7F8C8D"

TYPE_LABELS = {"c": "Clubs", "s": "Spades", "h": "Hearts",
               "d": "Diamonds", "g": "Grand", "n": "Null"}
FILTER_OPTIONS = ["All", "Last 30 Days", "Grand", "Suit Games"]
FILTER_MAP     = {"All": "all", "Last 30 Days": "last_30_days",
                  "Grand": "grand", "Suit Games": "suit_games"}

# --- page config (must be first Streamlit call) ---
st.set_page_config(page_title="THIS SKAT — Dashboard", layout="wide")

# --- custom CSS to match Alpine Minimalist design ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif !important; }

#MainMenu, footer, header { visibility: hidden; }

/* Metric tiles — white card with shadow */
[data-testid="stMetric"] {
    background: #FFFFFF;
    border-radius: 12px;
    padding: 20px 24px;
    box-shadow: 0 4px 20px rgba(0,0,0,0.05);
    text-align: center;
}
[data-testid="stMetricLabel"] > div {
    font-size: 0.8rem !important;
    color: #7F8C8D !important;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    font-weight: 500;
}
[data-testid="stMetricValue"] > div {
    font-size: 1.75rem !important;
    font-weight: 700 !important;
    color: #2C3E50 !important;
}

/* Sidebar brand */
[data-testid="stSidebar"] { border-right: 1px solid rgba(44,62,80,0.08); }
</style>
""", unsafe_allow_html=True)


# --- DB helpers ---
@st.cache_resource
def get_conn():
    conn = psycopg2.connect(DB_URL)
    conn.autocommit = True
    return conn


def get_user_by_id(user_id: str):
    with get_conn().cursor() as cur:
        cur.execute("SELECT id, email FROM users WHERE id = %s", (user_id,))
        return cur.fetchone()  # (id, email) or None


def load_games(user_id: str, filter_: str):
    query  = "SELECT raw_json, created_at FROM games WHERE user_id = %s"
    params = [user_id]

    if filter_ == "last_30_days":
        query  += " AND created_at >= %s"
        params.append(datetime.now(timezone.utc) - timedelta(days=30))
    elif filter_ == "grand":
        query += " AND game_type = 'g'"
    elif filter_ == "suit_games":
        query += " AND game_type IN ('c', 's', 'h', 'd')"

    query += " ORDER BY created_at"

    with get_conn().cursor() as cur:
        cur.execute(query, params)
        rows = cur.fetchall()

    games, dates = [], []
    for raw_json, created_at in rows:
        if isinstance(raw_json, str):
            raw_json = json.loads(raw_json)
        games.append(DomainGame(raw_json))
        dates.append(created_at.date())
    return games, dates


def decode_jwt_payload(token: str) -> dict:
    try:
        payload = token.split(".")[1]
        payload += "=" * (4 - len(payload) % 4)
        return json.loads(base64.urlsafe_b64decode(payload))
    except Exception:
        return {}


# --- Plotly layout helper ---
def plot_layout(title: str) -> dict:
    return dict(
        title=dict(text=title, font=dict(family="Inter", size=13, color=PRIMARY)),
        margin=dict(t=40, b=40, l=50, r=16),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color=PRIMARY),
    )


# ── Auth ─────────────────────────────────────────────────────────────────────

if "user_id" not in st.session_state:
    st.session_state.user_id = None
    st.session_state.email   = None

# Try to authenticate from URL token (only on first load)
if st.session_state.user_id is None:
    token = st.query_params.get("token")
    if token:
        payload = decode_jwt_payload(token)
        user_id = payload.get("sub")
        if user_id:
            row = get_user_by_id(user_id)
            if row:
                st.session_state.user_id = str(row[0])
                st.session_state.email   = row[1]

# Not authenticated → show error and link back to login
if st.session_state.user_id is None:
    st.title("THIS SKAT")
    st.error("Session not found or expired.")
    st.markdown(
        "Please **[sign in at the web app](http://localhost:5500/index.html)** "
        "and navigate to the dashboard from there."
    )
    st.stop()

# ── Sidebar ───────────────────────────────────────────────────────────────────

st.sidebar.title("THIS SKAT")
st.sidebar.caption(f"Signed in as **{st.session_state.email}**")
st.sidebar.markdown("---")

filter_label  = st.sidebar.radio("Filter", FILTER_OPTIONS)
active_filter = FILTER_MAP[filter_label]

st.sidebar.markdown("---")
st.sidebar.markdown("[← Import More Data](http://localhost:5500/import.html)")

if st.sidebar.button("Sign Out", use_container_width=True):
    st.session_state.user_id = None
    st.session_state.email   = None
    st.markdown(
        '<meta http-equiv="refresh" content="0;url=http://localhost:5500/index.html">',
        unsafe_allow_html=True,
    )
    st.stop()

# ── Dashboard ─────────────────────────────────────────────────────────────────

games, dates = load_games(st.session_state.user_id, active_filter)
total = len(games)

st.title("GAME ANALYTICS")

if total == 0:
    st.info(
        "No games for this filter. "
        "[Import data via the web app.](http://localhost:5500/import.html)"
    )
    st.stop()

# Stats row
wr = overall_win_rate(games)
ap = avg_points(games)
c1, c2, c3 = st.columns(3)
c1.metric("Total Games", total)
c2.metric("Win Rate",    f"{wr * 100:.1f}%")
c3.metric("Avg Points",  f"{ap:.1f}" if ap > 0 else "—")

st.divider()

# Trend chart
trend = win_rate_trend(games, dates)
fig_trend = go.Figure(go.Scatter(
    x=[p["date"] for p in trend],
    y=[p["win_rate"] for p in trend],
    mode="lines+markers",
    line=dict(color=SUCCESS, width=2),
    marker=dict(color=SUCCESS, size=5),
    hovertemplate="%{x}: %{y:.1%}<extra></extra>",
))
fig_trend.update_layout(
    **plot_layout("Win Rate Over Time"),
    yaxis=dict(tickformat=".0%", range=[0, 1]),
)
st.plotly_chart(fig_trend, use_container_width=True)

# Bottom row: suit + blunders
col_l, col_r = st.columns(2)

with col_l:
    by_trump = win_rate_by_trump(games)
    fig_suit = go.Figure(go.Bar(
        x=[TYPE_LABELS.get(k, k) for k in by_trump],
        y=list(by_trump.values()),
        marker_color=SUCCESS,
        hovertemplate="%{x}: %{y:.1%}<extra></extra>",
    ))
    fig_suit.update_layout(
        **plot_layout("Win Rate by Trump"),
        yaxis=dict(tickformat=".0%", range=[0, 1]),
    )
    st.plotly_chart(fig_suit, use_container_width=True)

with col_r:
    blunders = blunder_counts(games)
    fig_blunders = go.Figure(go.Bar(
        y=[k.replace("_", " ") for k in blunders],
        x=list(blunders.values()),
        orientation="h",
        marker_color=ALERT,
        hovertemplate="%{y}: %{x}<extra></extra>",
    ))
    fig_blunders.update_layout(
        **plot_layout("Blunder Counts"),
        xaxis=dict(dtick=1),
    )
    st.plotly_chart(fig_blunders, use_container_width=True)
