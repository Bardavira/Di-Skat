import json
import pathlib
import sys
from datetime import datetime, timedelta, timezone

from jose import jwt, JWTError

import psycopg2
import streamlit as st
import streamlit.components.v1 as components
import plotly.graph_objects as go

# --- reuse backend pure functions ---
sys.path.insert(0, str(pathlib.Path(__file__).parent / "backend"))
from app.analytics.metrics import (
    avg_points, blunder_counts, hand_quality, overall_win_rate, win_rate_by_trump, win_rate_trend,
)
from app.domain.game import Game as DomainGame

# --- constants ---
FONT_SCALES = {"small": 1.00, "medium": 1.15, "large": 1.30}

COLORS_LIGHT = {
    "bg":      "#ECF0F1",
    "primary": "#2C3E50",
    "success": "#18BC9C",
    "alert":   "#E67E22",
    "muted":   "#7F8C8D",
    "card":    "#FFFFFF",
    "border":  "#dde3e9",
    "grid":    "#ECF0F1",
}

COLORS_DARK = {
    "bg":      "#0F172A",
    "primary": "#ECF0F1",
    "success": "#2DD4BF",
    "alert":   "#FB923C",
    "muted":   "#94A3B8",
    "card":    "#1E293B",
    "border":  "#334155",
    "grid":    "#334155",
}


def get_colors() -> dict:
    if st.session_state.get("theme") == "dark":
        return COLORS_DARK
    return COLORS_LIGHT


SUIT_SYMBOLS = {"c": "♣", "s": "♠", "h": "♥", "d": "♦"}

BLUNDER_LABELS = {
    "missed_void":    "Missed Void",
    "incorrect_lead": "Incorrect Lead",
    "caught_with_10": "Caught with 10",
}

FILTER_OPTIONS = ["All", "Last 30 Days", "Grand", "Suit Games"]
FILTER_MAP     = {"All": "all", "Last 30 Days": "last_30_days",
                  "Grand": "grand", "Suit Games": "suit_games"}


def logo_html(colors: dict) -> str:
    return (
        f'<div style="display:grid;grid-template-columns:1fr 1fr;width:44px;'
        f'font-size:18px;color:{colors["primary"]};line-height:1.4;'
        f'text-align:center;font-weight:700;">'
        f'<span>♣</span><span>♠</span><span>♥</span><span>♦</span></div>'
    )


def build_css(colors: dict, scale: float) -> str:
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700&display=swap');

/* ── Streamlit chrome ──────────────────────────────── */
#MainMenu, footer, header {{ visibility: hidden; }}

/* ── App background ────────────────────────────────── */
body, [data-testid="stAppViewContainer"] {{
    background: {colors["bg"]} !important;
    color: {colors["primary"]} !important;
    font-size: {14 * scale:.1f}px;
}}

/* ── App font ──────────────────────────────────────── */
[data-testid="stAppViewContainer"] {{ font-family: 'Inter', sans-serif; }}

/* ── Main card — native Streamlit block container ──── */
[data-testid="stMainBlockContainer"] {{
    background: {colors["card"]};
    border-radius: 12px;
    box-shadow: 0 4px 20px rgba(0,0,0,0.05);
    padding: 40px !important;
    max-width: 1100px;
    margin: 0 auto;
}}

/* ── Section headings ──────────────────────────────── */
.thisskat-section-heading {{
    color: {colors["primary"]};
    font-weight: 700;
    font-size: {18 * scale:.1f}px;
    margin-top: 24px;
    margin-bottom: 16px;
}}

/* ── Title + subtitle ──────────────────────────────── */
.thisskat-title {{
    color: {colors["primary"]};
    font-weight: 700;
    font-size: {28 * scale:.1f}px;
    letter-spacing: 1px;
    text-transform: uppercase;
    margin-top: 24px;
    margin-bottom: 4px;
}}
.thisskat-subtitle {{
    color: {colors["muted"]};
    font-size: {14 * scale:.1f}px;
    margin-bottom: 0;
}}

/* ── Sidebar ───────────────────────────────────────── */
[data-testid="stSidebar"] {{
    background: {colors["card"]} !important;
    border-right: 1px solid {colors["border"]};
}}

/* ── Widget labels ─────────────────────────────────── */
[data-testid="stWidgetLabel"] p {{
    color: {colors["muted"]} !important;
}}

/* ── Pill filter — center the widget ──────────────── */
[data-testid="stRadio"] {{
    display: flex;
    justify-content: center;
}}
[data-testid="stRadio"] > div {{
    display: flex;
    justify-content: center;
}}

/* ── Pill filter — hide raw input ──────────────────── */
[data-testid="stRadio"] input[type="radio"] {{
    position: absolute; opacity: 0; width: 0; height: 0;
}}

/* ── Pill filter — hide Streamlit's custom circle ──── */
[data-testid="stRadio"] [role="radiogroup"] label > div:first-of-type {{
    display: none;
}}

/* ── Pill filter — pill bar container ─────────────── */
[data-testid="stRadio"] [role="radiogroup"] {{
    display: inline-flex;
    align-items: center;
    border: 1px solid {colors["border"]};
    border-radius: 999px;
    padding: 3px;
    gap: 2px;
    overflow: hidden;
    background: {colors["card"]};
}}

/* ── Pill filter — decorative dark indicator on left ─ */
[data-testid="stRadio"] [role="radiogroup"]::before {{
    content: "";
    display: inline-block;
    width: 12px;
    height: 28px;
    background: {colors["primary"]};
    border-radius: 999px;
    margin-right: 4px;
    flex-shrink: 0;
}}

/* ── Pill filter — each option label ──────────────── */
[data-testid="stRadio"] [role="radiogroup"] label {{
    padding: 8px 16px;
    border-radius: 999px;
    cursor: pointer;
    color: {colors["primary"]};
    font-size: 0.875rem;
    font-weight: 500;
    transition: background 0.15s, color 0.15s;
    user-select: none;
}}

/* ── Pill filter — active option ───────────────────── */
[data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) {{
    background: {colors["primary"]};
    color: {colors["card"]};
}}
</style>
"""


# --- page config (must be first Streamlit call) ---
st.set_page_config(page_title="THIS SKAT — Dashboard", layout="wide")

# Read theme from query param on first visit (set by dashboard.html bridge)
if "theme" not in st.session_state:
    qp_theme = st.query_params.get("theme", "light")
    st.session_state.theme = qp_theme if qp_theme in ("light", "dark") else "light"

# Read font size from query param on first visit
if "font_size" not in st.session_state:
    qp_font = st.query_params.get("font_size", "small")
    st.session_state.font_size = qp_font if qp_font in FONT_SCALES else "small"


# --- DB helpers ---
@st.cache_resource
def get_conn():
    conn = psycopg2.connect(st.secrets["DATABASE_URL"])
    conn.autocommit = True
    return conn


def get_user_by_id(user_id: str):
    with get_conn().cursor() as cur:
        cur.execute("SELECT id, email FROM users WHERE id = %s", (user_id,))
        return cur.fetchone()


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
        return jwt.decode(
            token,
            st.secrets["JWT_SECRET"],
            algorithms=[st.secrets.get("JWT_ALG", "HS256")],
        )
    except JWTError:
        return {}


# --- chart helpers ---
def _base_layout(colors: dict, scale: float, **kwargs) -> dict:
    return dict(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color=colors["primary"], size=12 * scale),
        **kwargs,
    )


def build_trend_chart(trend_data: list, colors: dict, scale: float) -> go.Figure:
    fig = go.Figure(go.Scatter(
        x=[p["date"] for p in trend_data],
        y=[p["win_rate"] for p in trend_data],
        mode="lines+markers",
        line=dict(color=colors["success"], width=3),
        marker=dict(color=colors["success"], size=6),
        hovertemplate="%{x}: %{y:.1%}<extra></extra>",
    ))
    fig.update_layout(
        **_base_layout(colors, scale, height=240, margin=dict(l=40, r=20, t=10, b=40)),
        yaxis=dict(
            tickformat=".0%",
            range=[0, 1],
            tickvals=[0, 0.25, 0.5, 0.75, 1],
            gridcolor=colors["grid"],
            tickfont=dict(color=colors["primary"], size=11 * scale),
        ),
        xaxis=dict(
            type="date",
            tickformat="%b %d %Y",
            tickfont=dict(color=colors["primary"], size=11 * scale),
        ),
    )
    return fig


def build_gauge(value: float, colors: dict, scale: float) -> go.Figure:
    bar_color = colors["success"] if value >= 61 else colors["alert"]
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        gauge=dict(
            axis=dict(
                range=[0, 120],
                tickvals=[0, 20, 40, 80, 100, 120],
                tickcolor=colors["muted"],
                tickfont=dict(color=colors["muted"], size=11 * scale),
            ),
            bar=dict(color=bar_color),
            threshold=dict(
                line=dict(color="#000000", width=3),
                thickness=0.75,
                value=61,
            ),
            bgcolor="rgba(0,0,0,0)",
        ),
        number=dict(
            valueformat=".1f",
            font=dict(color=colors["primary"], size=48 * scale),
        ),
    ))
    fig.update_layout(
        **_base_layout(colors, scale, height=240, margin=dict(l=40, r=20, t=10, b=40)),
    )
    return fig


def build_blunders_chart(counts: dict, colors: dict, scale: float) -> go.Figure:
    labels = [BLUNDER_LABELS.get(k, k) for k in counts]
    values = list(counts.values())
    max_val = max(values) if values and max(values) > 0 else 10
    fig = go.Figure(go.Bar(
        y=labels,
        x=values,
        orientation="h",
        marker_color=colors["alert"],
        text=values,
        textposition="outside",
        textfont=dict(color=colors["primary"], size=12 * scale),
        hovertemplate="%{y}: %{x}<extra></extra>",
    ))
    fig.update_layout(
        **_base_layout(colors, scale, height=220, margin=dict(l=120, r=40, t=10, b=20)),
        xaxis=dict(visible=False, range=[0, max_val * 1.4]),
        yaxis=dict(tickfont=dict(color=colors["primary"], size=11 * scale)),
    )
    return fig


def build_suit_matrix(by_trump: dict, colors: dict, scale: float) -> go.Figure:
    suit_data = {k: v for k, v in by_trump.items() if k in SUIT_SYMBOLS}
    labels = [SUIT_SYMBOLS[k] for k in suit_data]
    values = list(suit_data.values())
    fig = go.Figure(go.Bar(
        x=labels,
        y=values,
        marker_color=colors["success"],
        hovertemplate="%{x}: %{y:.1%}<extra></extra>",
    ))
    fig.update_layout(
        **_base_layout(colors, scale, height=220, margin=dict(l=40, r=20, t=10, b=40)),
        xaxis=dict(tickfont=dict(size=18 * scale, color=colors["primary"])),
        yaxis=dict(
            tickformat=".0%",
            range=[0, 1],
            tickfont=dict(color=colors["primary"], size=11 * scale),
        ),
    )
    return fig


# ── Auth ─────────────────────────────────────────────────────────────────────

if "user_id" not in st.session_state:
    st.session_state.user_id = None
    st.session_state.email   = None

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

if st.session_state.user_id is None:
    _frontend = st.secrets.get("FRONTEND_BASE_URL", "http://localhost:5500")
    colors = get_colors()
    scale  = FONT_SCALES[st.session_state.get("font_size", "small")]
    st.markdown(build_css(colors, scale), unsafe_allow_html=True)
    st.title("THIS SKAT")
    st.error("Session not found or expired.")
    st.markdown(
        f"Please **[sign in at the web app]({_frontend}/index.html)** "
        "and navigate to the dashboard from there."
    )
    st.stop()

# ── Sidebar — email + sign out + theme toggle ─────────────────────────────────

frontend = st.secrets.get("FRONTEND_BASE_URL", "http://localhost:5500")

st.sidebar.caption(f"Signed in as **{st.session_state.email}**")
if st.sidebar.button("Sign Out", use_container_width=True):
    st.session_state.user_id = None
    st.session_state.email   = None
    components.html(
        f'<script>window.top.location.href="{frontend}/logout.html";</script>',
        height=0,
    )
    st.stop()

st.sidebar.markdown("---")
# NOTE: Streamlit cannot write back to browser localStorage. Changes made
# here (theme or font size) won't update the HTML pages when the user
# navigates away. Prefer toggling from the HTML page controls.
is_dark = st.session_state.get("theme") == "dark"
if st.sidebar.toggle("Night theme", value=is_dark):
    st.session_state.theme = "dark"
else:
    st.session_state.theme = "light"

size_options = ["Small", "Medium", "Large"]
current_idx  = ["small", "medium", "large"].index(
                    st.session_state.get("font_size", "small"))
font_label = st.sidebar.radio(
    "Text size", size_options, index=current_idx, horizontal=True)
st.session_state.font_size = font_label.lower()

# Resolve palette and scale after sidebar controls
colors = get_colors()
scale  = FONT_SCALES[st.session_state.get("font_size", "small")]
st.markdown(build_css(colors, scale), unsafe_allow_html=True)

# ── Back to App link ──────────────────────────────────────────────────────────

st.markdown(
    f'<a href="{frontend}/import.html" target="_top" '
    f'style="font-size:14px;color:{colors["primary"]};font-weight:500;text-decoration:none;">← Back to App</a>',
    unsafe_allow_html=True,
)

# ── Top row: logo | centered pill filter ─────────────────────────────────────

col_logo, col_filter, _ = st.columns([1, 2, 1])
with col_logo:
    st.markdown(logo_html(colors), unsafe_allow_html=True)
with col_filter:
    filter_label = st.radio("", FILTER_OPTIONS, horizontal=True, label_visibility="collapsed")

active_filter = FILTER_MAP[filter_label]
games, dates  = load_games(st.session_state.user_id, active_filter)
total         = len(games)

# ── Title block ───────────────────────────────────────────────────────────────

st.markdown('<h1 class="thisskat-title">HISTORICAL DASHBOARD</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="thisskat-subtitle">Analyze your past performance and identify trends.</p>',
    unsafe_allow_html=True,
)

# ── Empty state ───────────────────────────────────────────────────────────────

if total == 0:
    st.markdown(
        f'<p style="text-align:center;color:{colors["muted"]};margin-top:48px;">'
        f'No games yet — <a href="{frontend}/import.html" target="_top">'
        f'import some to get started</a>.</p>',
        unsafe_allow_html=True,
    )
    st.stop()

# ── Compute all metrics once ──────────────────────────────────────────────────

wr       = overall_win_rate(games)
ap       = avg_points(games)
trend    = win_rate_trend(games, dates)
blunders = blunder_counts(games)
by_trump = win_rate_by_trump(games)
hq       = hand_quality(games)

# ── Section 0: Hand Quality ───────────────────────────────────────────────────

st.markdown('<p class="thisskat-section-heading">Hand Quality</p>', unsafe_allow_html=True)

hq_cols = st.columns(4)
hq_tiles = [
    ("AVG JACKS",    f'{hq["avg_jacks"]:.1f}'),
    ("AVG ACES",     f'{hq["avg_aces"]:.1f}'),
    ("LONGEST SUIT", f'{hq["avg_longest_suit"]:.1f}'),
    ("RICH HANDS",   f'{hq["rich_hands_pct"]:.0%}'),
]
for col, (label, value) in zip(hq_cols, hq_tiles):
    with col:
        st.markdown(
            f'<div style="background:{colors["card"]};border-radius:8px;'
            f'padding:16px;text-align:center;'
            f'box-shadow:0 2px 8px rgba(0,0,0,0.06);">'
            f'<div style="font-size:{12*scale:.0f}px;color:{colors["muted"]};'
            f'text-transform:uppercase;letter-spacing:0.05em;margin-bottom:8px;">{label}</div>'
            f'<div style="font-size:{32*scale:.0f}px;font-weight:700;'
            f'color:{colors["primary"]};">{value}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

st.markdown(
    f'<p style="font-size:{12*scale:.0f}px;color:{colors["muted"]};'
    f'font-style:italic;margin-top:8px;">'
    f'Hand quality indicators based on community feedback from CBS players. '
    f'Rich hands defined as ≥2 Jacks or longest suit ≥5 cards.</p>',
    unsafe_allow_html=True,
)

# ── Section 1: Trend Summary ──────────────────────────────────────────────────

st.markdown('<p class="thisskat-section-heading">Trend Summary</p>', unsafe_allow_html=True)

col_l, col_r = st.columns(2, gap="medium")

with col_l:
    st.markdown(
        f'<span style="font-size:12px;color:{colors["muted"]};">Win Rate % (Overall)</span>'
        f'<span style="font-size:12px;color:{colors["muted"]};float:right;">{filter_label}</span>',
        unsafe_allow_html=True,
    )
    st.plotly_chart(build_trend_chart(trend, colors, scale), use_container_width=True,
                    config={"displayModeBar": False})

with col_r:
    st.markdown(
        f'<span style="font-size:12px;color:{colors["muted"]};">Avg Points vs. 61 Threshold</span>',
        unsafe_allow_html=True,
    )
    st.plotly_chart(build_gauge(ap, colors, scale), use_container_width=True,
                    config={"displayModeBar": False})
    st.markdown(
        f'<p style="text-align:center;font-size:12px;color:{colors["muted"]};margin-top:-8px;">'
        f'AVG POINTS: {ap:.1f}</p>',
        unsafe_allow_html=True,
    )

# ── Section 2: Error & Insight ────────────────────────────────────────────────

st.markdown(
    '<p class="thisskat-section-heading" style="margin-top:32px;">Error &amp; Insight</p>',
    unsafe_allow_html=True,
)

col_l2, col_r2 = st.columns(2, gap="medium")

with col_l2:
    st.markdown(
        f'<h3 style="color:{colors["primary"]};font-weight:700;font-size:16px;margin:0 0 4px;">BLUNDER REPORT</h3>'
        f'<p style="color:{colors["muted"]};font-size:12px;margin:0 0 12px;">Last 30 Days</p>',
        unsafe_allow_html=True,
    )
    st.plotly_chart(build_blunders_chart(blunders, colors, scale), use_container_width=True,
                    config={"displayModeBar": False})

with col_r2:
    st.markdown(
        f'<h3 style="color:{colors["primary"]};font-weight:700;font-size:16px;margin:0 0 4px;">SUIT PERFORMANCE MATRIX</h3>'
        f'<p style="color:{colors["muted"]};font-size:12px;margin:0 0 12px;">Win Rate % as Trump</p>',
        unsafe_allow_html=True,
    )
    st.plotly_chart(build_suit_matrix(by_trump, colors, scale), use_container_width=True,
                    config={"displayModeBar": False})
