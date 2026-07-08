import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
import pandas as pd

# ---------------------------------------------------------------
# PAGE CONFIG + PALETTE
# ---------------------------------------------------------------
st.set_page_config(
    page_title="Committee — Investment Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

BG = "#15130F"
PANEL = "#1B1815"
PANEL_ALT = "#201C18"
BORDER = "#2C2721"
TEXT = "#EEEAE3"
TEXT_SOFT = "#F3EEE6"
TEXT_BRIGHT = "#FFF8EF"
MUTED = "#B8AEA0"
BRAND = "#7C9A94"
ACCENT = "#C97C4B"
BUY = "#8FBB9C"
SELL = "#CE8073"

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;600&display=swap');

html, body, [class*="css"] {{
    font-family: 'Inter', sans-serif;
}}

.stApp {{
    background-color: {BG};
    color: {TEXT};
}}

section[data-testid="stSidebar"] {{
    background-color: {PANEL};
    border-right: 1px solid {BORDER};
}}

h1, h2, h3 {{
    font-family: 'Space Grotesk', sans-serif !important;
}}

.brand-title {{
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 24px;
    color: {TEXT_BRIGHT};
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 6px 0 20px 0;
    letter-spacing: 0.3px;
}}

.brand-dot {{
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: {ACCENT};
    flex-shrink: 0;
}}

.nav-note {{
    color: {MUTED};
    font-size: 13px;
    line-height: 1.7;
    border-top: 1px solid {BORDER};
    padding-top: 12px;
    margin-top: 14px;
}}

.card {{
    background: {PANEL};
    border: 1px solid {BORDER};
    border-radius: 10px;
    padding: 16px 18px;
    animation: fadeUp .4s ease both;
}}

.card-label {{
    font-size: 11.5px;
    font-weight: 600;
    color: {MUTED};
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 10px;
}}

@keyframes fadeUp {{
    from {{ opacity: 0; transform: translateY(8px); }}
    to {{ opacity: 1; transform: translateY(0); }}
}}

.agent-card {{
    background: {PANEL_ALT};
    border: 1px solid {BORDER};
    border-radius: 8px;
    padding: 11px 13px;
    margin-bottom: 10px;
    animation: fadeUp .45s ease both;
}}

.agent-head {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 5px;
}}

.agent-name {{
    font-size: 12.5px;
    font-weight: 600;
}}

.agent-note {{
    font-size: 11.5px;
    color: {MUTED};
    line-height: 1.4;
}}

.tag {{
    font-size: 10px;
    font-weight: 700;
    padding: 3px 8px;
    border-radius: 20px;
    letter-spacing: 0.3px;
}}

.tag-buy {{
    color: {BUY};
    background: rgba(143,187,156,0.14);
}}

.tag-sell {{
    color: {SELL};
    background: rgba(206,128,115,0.14);
}}

.tag-hold {{
    color: {MUTED};
    background: {PANEL_ALT};
}}

.watch-row {{
    display: flex;
    justify-content: space-between;
    padding: 8px 2px;
    border-bottom: 1px solid {BORDER};
    font-size: 13px;
}}

.watch-row:last-child {{
    border-bottom: none;
}}

.footnote {{
    margin-top: 18px;
    padding: 13px 16px;
    border: 1px dashed {BORDER};
    border-radius: 10px;
    font-size: 12px;
    color: {MUTED};
    line-height: 1.6;
}}

.footnote b {{
    color: {BRAND};
}}

div.stButton > button {{
    background: {ACCENT};
    color: #1B1204;
    border: none;
    font-weight: 600;
    border-radius: 8px;
}}

div.stButton > button:hover {{
    filter: brightness(1.08);
    color: #1B1204;
}}

div.stButton > button:focus {{
    box-shadow: none;
    outline: none;
}}

/* Sidebar radio text: lighter + bigger */
section[data-testid="stSidebar"] div[role="radiogroup"] {{
    gap: 4px;
}}

section[data-testid="stSidebar"] div[role="radiogroup"] label[data-baseweb="radio"] {{
    padding: 6px 4px;
    border-radius: 8px;
}}

section[data-testid="stSidebar"] div[role="radiogroup"] label[data-baseweb="radio"] > div {{
    color: {TEXT_SOFT} !important;
    font-size: 17px !important;
    font-weight: 500 !important;
    line-height: 1.35 !important;
    opacity: 1 !important;
}}

section[data-testid="stSidebar"] div[role="radiogroup"] label[data-baseweb="radio"]:hover > div {{
    color: {TEXT_BRIGHT} !important;
}}

section[data-testid="stSidebar"] div[role="radiogroup"] label[data-baseweb="radio"] svg {{
    transform: scale(1.08);
}}

section[data-testid="stSidebar"] div[role="radiogroup"] label[data-baseweb="radio"] input:checked + div,
section[data-testid="stSidebar"] div[role="radiogroup"] label[data-baseweb="radio"][aria-checked="true"] > div {{
    color: {TEXT_BRIGHT} !important;
    font-weight: 600 !important;
}}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------
# DATA LAYER — real yfinance calls, cached for 60s
# ---------------------------------------------------------------
WATCHLIST = ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ITC.NS"]

@st.cache_data(ttl=60, show_spinner=False)
def get_quote(symbol: str):
    try:
        info = yf.Ticker(symbol).fast_info
        last = info["lastPrice"]
        prev = info["previousClose"]
        return {
            "symbol": symbol,
            "price": last,
            "prevClose": prev,
            "open": info["open"],
            "high": info["dayHigh"],
            "low": info["dayLow"],
            "changePct": (last - prev) / prev * 100 if prev else 0.0,
            "currency": info.get("currency", "INR"),
            "live": True,
        }
    except Exception:
        seed = sum(ord(c) for c in symbol)
        base = 500 + (seed % 2500)
        change = ((seed * 7) % 600 - 300) / 100
        price = base * (1 + change / 100)
        return {
            "symbol": symbol,
            "price": price,
            "prevClose": base,
            "open": base,
            "high": price * 1.012,
            "low": price * 0.988,
            "changePct": change,
            "currency": "INR",
            "live": False,
        }

AGENTS = [
    ("Fundamental", lambda q: ("buy", "Price action supports underlying valuation.") if q["changePct"] > 0
        else ("hold", "No strong valuation signal either way.")),
    ("Technical", lambda q: ("buy", f"Momentum strongly positive ({q['changePct']:.2f}%).") if q["changePct"] > 1.5
        else (("sell", "Downward momentum, below recent range.") if q["changePct"] < -1.5
        else ("hold", "Trading within a narrow range."))),
    ("Macroeconomic", lambda q: ("hold", "No macro override signal detected today.")),
    ("Sentiment", lambda q: ("buy", "Price move suggests net-positive market mood.") if q["changePct"] > 0
        else ("sell", "Price move suggests cautious market mood.")),
    ("Risk Manager", lambda q: ("sell", "Volatility elevated — flagged for review.") if abs(q["changePct"]) > 2.5
        else ("hold", "Volatility within acceptable bounds.")),
    ("Compliance", lambda q: ("hold", "No policy or regulatory constraints triggered.")),
]

def tag_html(verdict: str) -> str:
    arrow = {"buy": "▲", "sell": "▼", "hold": "●"}[verdict]
    return f'<span class="tag tag-{verdict}">{arrow} {verdict.upper()}</span>'

# ---------------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------------
with st.sidebar:
    st.markdown(
        f'<div class="brand-title"><span class="brand-dot"></span>COMMITTEE</div>',
        unsafe_allow_html=True
    )
    st.radio(
        "Navigate",
        ["Dashboard", "Watchlist", "Stock Search", "Committee", "Reports", "Settings"],
        label_visibility="collapsed"
    )
    st.markdown(
        '<div class="nav-note">Phase 1 · Live NSE/BSE data via yfinance<br>Phase 2 · Real agent backend (LangGraph)</div>',
        unsafe_allow_html=True
    )

# ---------------------------------------------------------------
# TOP BAR
# ---------------------------------------------------------------
if "symbol" not in st.session_state:
    st.session_state.symbol = "RELIANCE.NS"

top_l, top_r = st.columns([3, 2])

with top_l:
    st.markdown(
        "<h1 style='font-size:22px; margin-bottom:0;'>Investment Committee</h1>",
        unsafe_allow_html=True
    )
    st.markdown(
        f"<p style='color:{MUTED}; font-size:13px; margin-top:2px;'>NSE & BSE live data · no API key required</p>",
        unsafe_allow_html=True
    )

with top_r:
    c1, c2 = st.columns([3, 1])
    ticker_in = c1.text_input(
        "Ticker",
        value=st.session_state.symbol,
        label_visibility="collapsed",
        help="Use .NS for NSE (e.g. TCS.NS) or .BO for BSE (e.g. TCS.BO)"
    )
    if c2.button("Analyze"):
        st.session_state.symbol = ticker_in.strip().upper()

symbol = st.session_state.symbol
quote = get_quote(symbol)

# ---------------------------------------------------------------
# MAIN GRID
# ---------------------------------------------------------------
col_left, col_mid, col_right = st.columns([1.1, 1.6, 1])

# ---- LEFT: snapshot + sparkline + watchlist ----
with col_left:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-label">Snapshot</div>', unsafe_allow_html=True)
    st.markdown(
        f"<div style='font-family:Space Grotesk; font-size:19px; font-weight:600;'>{quote['symbol']}</div>",
        unsafe_allow_html=True
    )
    st.caption("Live · yfinance (NSE/BSE)" if quote["live"] else "Demo data — live fetch failed, showing fallback")

    st.metric(label="Price", value=f"₹{quote['price']:.2f}", delta=f"{quote['changePct']:.2f}%")

    spark_df = pd.DataFrame({
        "Point": ["Prev Close", "Open", "Low", "High", "Now"],
        "Value": [quote["prevClose"], quote["open"], quote["low"], quote["high"], quote["price"]],
    })

    fig = go.Figure(go.Scatter(
        x=spark_df["Point"],
        y=spark_df["Value"],
        mode="lines+markers",
        line=dict(color=BRAND, width=2),
        marker=dict(size=5, color=BRAND),
        fill="tozeroy",
        fillcolor="rgba(124,154,148,0.12)"
    ))
    fig.update_layout(
        height=170,
        margin=dict(l=10, r=10, t=10, b=10),
        paper_bgcolor=PANEL,
        plot_bgcolor=PANEL,
        xaxis=dict(color=MUTED, showgrid=False),
        yaxis=dict(color=MUTED, showgrid=False, visible=False)
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.caption("Real session values — prev close, open, low, high, current")
    st.markdown('</div>', unsafe_allow_html=True)

    st.write("")
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-label">Watchlist</div>', unsafe_allow_html=True)

    for wsym in WATCHLIST:
        wq = get_quote(wsym)
        color = BUY if wq["changePct"] >= 0 else SELL
        wc1, wc2 = st.columns([2, 2])

        with wc1:
            if st.button(wsym.replace(".NS", ""), key=f"wl_{wsym}", use_container_width=True):
                st.session_state.symbol = wsym
                st.rerun()

        with wc2:
            st.markdown(
                f"""<div style="text-align:right; padding-top:8px; font-family:'JetBrains Mono'; color:{color};">₹{wq['price']:.2f}</div>""",
                unsafe_allow_html=True
            )

    st.caption("Click a symbol to load it into the snapshot")
    st.markdown('</div>', unsafe_allow_html=True)

# ---- MIDDLE: agents ----
with col_mid:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-label">Specialized Analyst Agents</div>', unsafe_allow_html=True)

    results = []
    ac1, ac2 = st.columns(2)

    for i, (name, logic) in enumerate(AGENTS):
        verdict, note = logic(quote)
        results.append(verdict)
        target = ac1 if i % 2 == 0 else ac2
        target.markdown(f"""
        <div class="agent-card">
            <div class="agent-head"><span class="agent-name">{name}</span>{tag_html(verdict)}</div>
            <div class="agent-note">{note}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

# ---- RIGHT: consensus gauge ----
with col_right:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-label">Consensus</div>', unsafe_allow_html=True)

    score_map = {"buy": 1, "hold": 0, "sell": -1}
    avg = sum(score_map[v] for v in results) / len(results)
    label = "BUY" if avg > 0.15 else ("SELL" if avg < -0.15 else "HOLD")
    gauge_color = BUY if avg > 0.15 else (SELL if avg < -0.15 else ACCENT)
    confidence = min(95, round(40 + abs(avg) * 55 + abs(quote["changePct"]) * 3))

    fig_g = go.Figure(go.Indicator(
        mode="gauge",
        value=confidence,
        gauge={
            "axis": {"range": [0, 100], "visible": False},
            "bar": {"color": gauge_color, "thickness": 0.32},
            "bgcolor": PANEL_ALT,
            "borderwidth": 0,
            "shape": "angular",
        },
    ))
    fig_g.add_annotation(
        x=0.5, y=0.38, text=label, showarrow=False,
        font=dict(size=30, color=gauge_color, family="Space Grotesk")
    )
    fig_g.update_layout(
        height=170,
        margin=dict(l=10, r=10, t=30, b=0),
        paper_bgcolor=PANEL,
        font=dict(color=TEXT)
    )
    st.plotly_chart(fig_g, use_container_width=True, config={"displayModeBar": False})

    st.markdown(
        f"<div style='text-align:center; font-size:11px; color:{MUTED}; text-transform:uppercase; margin-top:-10px;'>Directional consensus</div>",
        unsafe_allow_html=True
    )

    st.markdown(f"""
    <div style="width:100%; height:6px; background:{PANEL_ALT}; border-radius:4px; margin-top:14px; overflow:hidden;">
        <div style="height:100%; width:{confidence}%; background:linear-gradient(90deg, {BRAND}, {ACCENT}); border-radius:4px;"></div>
    </div>
    <div style="display:flex; justify-content:space-between; font-size:11px; color:{MUTED}; margin-top:5px;">
        <span>Confidence</span><span>{confidence}%</span>
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    st.markdown(f"""
    <div style="font-size:11.5px; color:{MUTED}; line-height:1.5; border-top:1px dashed {BORDER}; padding-top:10px;">
        <b style="color:{TEXT};">Evidence Fusion:</b> {quote['symbol']} moved {quote['changePct']:+.2f}% — weighted across {len(results)} agents.<br><br>
        <b style="color:{TEXT};">Critic Agent:</b> a single-day move alone is a weak signal — cross-check fundamentals before acting.
    </div>
    """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ---------------------------------------------------------------
# FOOTNOTE
# ---------------------------------------------------------------
st.markdown(f"""
<div class="footnote">
    <b>How this works:</b> price data comes from a real, live call to Yahoo
    Finance via the free <code>yfinance</code> library — no key needed, covers NSE (.NS) and BSE (.BO) tickers.
    The 6 agent verdicts and consensus gauge are simple rules reacting to that real price movement. Real AI
    reasoning (per the architecture diagram — LangGraph + an LLM) is Phase 2, and needs a small Python backend
    this Streamlit app can later call.
</div>
""", unsafe_allow_html=True)