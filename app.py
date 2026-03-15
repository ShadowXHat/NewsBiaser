import streamlit as st
import google.generativeai as genai
import json
import time
import math

# --- 1. CONFIGURATION ---
st.set_page_config(
    page_title="BiasBreaker — AI News Neutralizer",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded",
)

genai.configure(api_key="API-KEY")

# ── Session state defaults ──
if "history" not in st.session_state:
    st.session_state.history = []
if "result" not in st.session_state:
    st.session_state.result = None

# --- 2. THE SMART AI ENGINE ---
@st.cache_resource(show_spinner=False)
def get_working_model():
    try:
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods and 'gemini' in m.name:
                return m.name
        return "gemini-pro"
    except Exception:
        return "gemini-pro"

def analyze_bias(text):
    model_name = get_working_model()
    system_prompt = """
    You are an expert Media Linguist. Analyze the text for:
    * Framing Bias (spin)
    * Sensationalism (emotional language)
    * Omission (missing context)

    Output STRICTLY in this JSON format:
    {
        "bias_score": (int 0-100),
        "bias_level": "Low/Medium/High",
        "bias_types": {
            "framing": (int 0-100),
            "sensationalism": (int 0-100),
            "omission": (int 0-100)
        },
        "indicators": ["term 1", "term 2"],
        "explanation": "Brief explanation.",
        "neutral_rewrite": "The article rewritten in a dry, factual tone."
    }
    """
    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(f"{system_prompt}\n\nTEXT TO ANALYZE:\n{text}")
        clean_text = response.text.replace("```json", "").replace("```", "").strip()
        return json.loads(clean_text)
    except Exception as e:
        return {"bias_score": 0, "neutral_rewrite": f"Error: {str(e)}"}

# --- 3. PREMIUM CSS ---
st.markdown("""
<style>
/* ── Import Google Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Playfair+Display:wght@700;800;900&display=swap');

/* ── Animated gradient background ── */
[data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
    background-size: 400% 400%;
    animation: gradientShift 15s ease infinite;
}
@keyframes gradientShift {
    0%   { background-position: 0% 50%; }
    50%  { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

/* ── Base text color ── */
[data-testid="stAppViewContainer"], 
[data-testid="stAppViewContainer"] * {
    color: #e0e0e0;
}

/* ── Sidebar — frosted glass ── */
[data-testid="stSidebar"] {
    background: rgba(15, 12, 41, 0.85) !important;
    backdrop-filter: blur(20px);
    border-right: 1px solid rgba(255,255,255,0.08);
}
[data-testid="stSidebar"] * { color: #d0d0f0 !important; }

/* ── Glass card mixin ── */
.glass-card {
    background: rgba(255,255,255,0.06);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 20px;
    padding: 28px;
    margin-bottom: 20px;
    transition: transform 0.3s ease, box-shadow 0.3s ease;
}
.glass-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 40px rgba(108, 99, 255, 0.25);
}

/* ── Hero header ── */
.hero-title {
    font-family: 'Playfair Display', serif;
    font-size: 3.6rem;
    font-weight: 900;
    background: linear-gradient(135deg, #a78bfa 0%, #6c63ff 40%, #38bdf8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-align: center;
    margin-bottom: 0;
    line-height: 1.15;
    letter-spacing: -1px;
    animation: fadeInDown 0.8s ease;
}
.hero-subtitle {
    font-family: 'Inter', sans-serif;
    font-size: 1.15rem;
    font-weight: 400;
    color: rgba(200,200,240,0.7);
    text-align: center;
    margin-top: 6px;
    margin-bottom: 32px;
    letter-spacing: 3px;
    text-transform: uppercase;
    animation: fadeInUp 0.8s ease;
}

@keyframes fadeInDown {
    from { opacity: 0; transform: translateY(-30px); }
    to   { opacity: 1; transform: translateY(0); }
}
@keyframes fadeInUp {
    from { opacity: 0; transform: translateY(20px); }
    to   { opacity: 1; transform: translateY(0); }
}

/* ── SVG gauge ── */
.gauge-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    animation: fadeInUp 0.6s ease;
}
.gauge-label {
    font-family: 'Inter', sans-serif;
    font-size: 0.85rem;
    font-weight: 600;
    color: rgba(200,200,240,0.6);
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-top: 10px;
}

/* ── Metric tiles ── */
.metric-row {
    display: flex;
    gap: 14px;
    margin: 18px 0;
    flex-wrap: wrap;
}
.metric-tile {
    flex: 1;
    min-width: 120px;
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 14px;
    padding: 18px 14px;
    text-align: center;
    transition: transform 0.25s ease;
}
.metric-tile:hover { transform: scale(1.04); }
.metric-tile .label {
    font-family: 'Inter', sans-serif;
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    color: rgba(200,200,240,0.55);
    margin-bottom: 6px;
}
.metric-tile .value {
    font-family: 'Inter', sans-serif;
    font-size: 1.6rem;
    font-weight: 800;
}

/* ── Indicator badges ── */
.badge-row { display: flex; flex-wrap: wrap; gap: 8px; margin: 12px 0; }
.badge {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    background: rgba(239, 68, 68, 0.15);
    border: 1px solid rgba(239, 68, 68, 0.35);
    color: #fca5a5 !important;
    padding: 6px 14px;
    border-radius: 999px;
    font-family: 'Inter', sans-serif;
    font-size: 0.82rem;
    font-weight: 500;
    transition: background 0.2s;
}
.badge:hover { background: rgba(239, 68, 68, 0.25); }

/* ── Neutral rewrite card ── */
.rewrite-card {
    background: rgba(56, 189, 248, 0.07);
    border: 1px solid rgba(56, 189, 248, 0.2);
    border-radius: 16px;
    padding: 24px;
    font-family: 'Inter', sans-serif;
    font-size: 1rem;
    line-height: 1.75;
    color: #c4e0f3 !important;
}
.rewrite-card p { color: #c4e0f3 !important; }

/* ── Section titles ── */
.section-title {
    font-family: 'Inter', sans-serif;
    font-size: 1.05rem;
    font-weight: 700;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: rgba(167,139,250,0.85) !important;
    margin-bottom: 14px;
    display: flex; align-items: center; gap: 8px;
}

/* ── Primary button glow ── */
[data-testid="stAppViewContainer"] button[kind="primary"],
[data-testid="stAppViewContainer"] .stButton > button {
    background: linear-gradient(135deg, #6c63ff, #a78bfa) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 14px 28px !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 1rem !important;
    font-weight: 700 !important;
    letter-spacing: 1px;
    width: 100%;
    transition: all 0.3s ease !important;
    box-shadow: 0 4px 20px rgba(108,99,255,0.35) !important;
}
[data-testid="stAppViewContainer"] button[kind="primary"]:hover,
[data-testid="stAppViewContainer"] .stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 30px rgba(108,99,255,0.55) !important;
}

/* ── Textarea styling ── */
[data-testid="stAppViewContainer"] textarea {
    background: #1a1730 !important;
    border: 1px solid rgba(167,139,250,0.3) !important;
    border-radius: 14px !important;
    color: #eeeef5 !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.95rem !important;
    padding: 16px !important;
    transition: border-color 0.3s, box-shadow 0.3s !important;
    caret-color: #a78bfa !important;
}
[data-testid="stAppViewContainer"] textarea::placeholder {
    color: rgba(200,200,240,0.35) !important;
}
[data-testid="stAppViewContainer"] textarea:focus {
    border-color: rgba(108,99,255,0.7) !important;
    box-shadow: 0 0 24px rgba(108,99,255,0.2) !important;
    background: #1e1b38 !important;
}
/* ── Text input styling (also fix any stTextInput) ── */
[data-testid="stAppViewContainer"] [data-testid="stTextArea"] {
    background: transparent !important;
}
[data-testid="stAppViewContainer"] [data-baseweb="textarea"] {
    background-color: #1a1730 !important;
    border-radius: 14px !important;
}

/* ── Download button secondary ── */
[data-testid="stDownloadButton"] button {
    background: rgba(56,189,248,0.12) !important;
    border: 1px solid rgba(56,189,248,0.3) !important;
    color: #7dd3fc !important;
    border-radius: 12px !important;
    font-weight: 600 !important;
}
[data-testid="stDownloadButton"] button:hover {
    background: rgba(56,189,248,0.22) !important;
}

/* ── Tabs override ── */
[data-testid="stAppViewContainer"] .stTabs [data-baseweb="tab-list"] {
    gap: 0;
    background: rgba(255,255,255,0.04);
    border-radius: 14px;
    padding: 4px;
}
[data-testid="stAppViewContainer"] .stTabs [data-baseweb="tab"] {
    border-radius: 11px;
    padding: 10px 22px;
    font-family: 'Inter', sans-serif;
    font-weight: 600;
    font-size: 0.88rem;
    color: rgba(200,200,240,0.6) !important;
    letter-spacing: 0.5px;
}
[data-testid="stAppViewContainer"] .stTabs [aria-selected="true"] {
    background: rgba(108,99,255,0.25) !important;
    color: #c4b5fd !important;
}

/* ── Sidebar divider ── */
.sidebar-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(167,139,250,0.4), transparent);
    margin: 18px 0;
}

/* ── Stat footer ── */
.stat-footer {
    display: flex;
    justify-content: center;
    gap: 40px;
    margin-top: 40px;
    padding: 20px 0;
    border-top: 1px solid rgba(255,255,255,0.06);
    animation: fadeInUp 1s ease;
}
.stat-footer .stat { text-align: center; }
.stat-footer .stat .num {
    font-family: 'Inter', sans-serif;
    font-size: 1.8rem;
    font-weight: 800;
    background: linear-gradient(135deg, #a78bfa, #38bdf8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.stat-footer .stat .desc {
    font-family: 'Inter', sans-serif;
    font-size: 0.75rem;
    color: rgba(200,200,240,0.45);
    letter-spacing: 1.5px;
    text-transform: uppercase;
}

/* ── Hide default Streamlit footer/header ── */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header { visibility: hidden; }

/* ── Spinner custom color ── */
[data-testid="stSpinner"] > div { color: #a78bfa !important; }

/* ── Sample article cards ──*/
.sample-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 14px;
    padding: 16px 18px;
    cursor: pointer;
    transition: all 0.25s ease;
    margin-bottom: 10px;
}
.sample-card:hover {
    background: rgba(108,99,255,0.12);
    border-color: rgba(108,99,255,0.3);
}
.sample-card .tag {
    font-size: 0.68rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    color: #a78bfa !important;
    margin-bottom: 6px;
}
.sample-card .snippet {
    font-size: 0.85rem;
    color: rgba(200,200,240,0.65) !important;
    line-height: 1.5;
}

/* ── Explanation box ── */
.explanation-box {
    background: rgba(167,139,250,0.07);
    border-left: 3px solid #a78bfa;
    border-radius: 0 12px 12px 0;
    padding: 18px 22px;
    margin-top: 14px;
    font-size: 0.95rem;
    line-height: 1.7;
    color: #d4ccf0 !important;
}

/* ── History pill ── */
.history-pill {
    display: flex; justify-content: space-between; align-items: center;
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 12px 16px;
    margin-bottom: 8px;
    font-size: 0.82rem;
}
.history-pill .score-badge {
    padding: 3px 12px;
    border-radius: 999px;
    font-weight: 700;
    font-size: 0.78rem;
}
</style>
""", unsafe_allow_html=True)


# --- 4. HELPER: SVG Gauge ---
def render_gauge(score):
    """Renders a clean animated SVG semicircular gauge."""
    if score < 30:
        color, glow = "#22c55e", "rgba(34,197,94,0.4)"
        label = "LOW BIAS"
    elif score < 70:
        color, glow = "#f59e0b", "rgba(245,158,11,0.4)"
        label = "MEDIUM BIAS"
    else:
        color, glow = "#ef4444", "rgba(239,68,68,0.4)"
        label = "HIGH BIAS"

    radius = 80
    circumference = math.pi * radius
    offset = circumference - (score / 100) * circumference

    svg = f"""
    <div class="gauge-container">
      <svg width="220" height="140" viewBox="0 0 220 140">
        <defs>
          <filter id="glow"><feGaussianBlur stdDeviation="4" result="coloredBlur"/>
            <feMerge><feMergeNode in="coloredBlur"/><feMergeNode in="SourceGraphic"/></feMerge>
          </filter>
        </defs>
        <!-- Background arc -->
        <path d="M 30 130 A 80 80 0 0 1 190 130" fill="none" stroke="rgba(255,255,255,0.08)" stroke-width="14" stroke-linecap="round"/>
        <!-- Score arc -->
        <path d="M 30 130 A 80 80 0 0 1 190 130" fill="none" stroke="{color}" stroke-width="14" stroke-linecap="round"
              stroke-dasharray="{circumference}" stroke-dashoffset="{offset}" filter="url(#glow)"
              style="transition: stroke-dashoffset 1.2s ease;">
          <animate attributeName="stroke-dashoffset" from="{circumference}" to="{offset}" dur="1.2s" fill="freeze"/>
        </path>
        <!-- Score text -->
        <text x="110" y="105" text-anchor="middle" font-family="Inter, sans-serif" font-size="36" font-weight="800" fill="{color}">{score}</text>
        <text x="110" y="125" text-anchor="middle" font-family="Inter, sans-serif" font-size="11" font-weight="600" fill="rgba(200,200,240,0.5)" letter-spacing="2">/ 100</text>
      </svg>
      <div class="gauge-label" style="color: {color}">{label}</div>
    </div>
    """
    return svg


# --- 5. SAMPLE ARTICLES ---
SAMPLE_ARTICLES = {
    "Political Spin": "The radical new policy, pushed through by extremists in the party, threatens to destroy decades of progress. Critics are outraged and experts warn of catastrophic consequences for the economy. This reckless move shows complete disregard for ordinary citizens.",
    "Sensationalist Tech": "In a SHOCKING twist, the tech giants are secretly plotting to control your every move! Insiders reveal a terrifying plan that could END privacy as we know it. You won't BELIEVE what they're doing with your data!",
    "Subtle Framing": "The government's new education reform, which officials call 'modernization', will reduce funding to traditional programs. Supporters say it promotes innovation, while the plan has faced quiet resistance from teachers' unions concerned about job security.",
}


# --- 6. SIDEBAR ---
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 10px 0 4px 0;">
        <div style="font-size: 2.8rem;">⚖️</div>
        <div style="font-family: 'Playfair Display', serif; font-size: 1.5rem; font-weight: 800;
                    background: linear-gradient(135deg, #a78bfa, #38bdf8);
                    -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
            BiasBreaker
        </div>
        <div style="font-size: 0.7rem; letter-spacing: 3px; color: rgba(200,200,240,0.45); text-transform: uppercase; margin-top: 2px;">
            News Neutralizer
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sidebar-divider"></div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="padding: 0 4px;">
        <div style="font-size: 0.72rem; font-weight: 700; letter-spacing: 2px; text-transform: uppercase; color: rgba(167,139,250,0.7); margin-bottom: 10px;">🎯 Mission</div>
        <div style="font-size: 0.88rem; line-height: 1.6; color: rgba(200,200,240,0.6);">
            Empowering media literacy by using AI to detect emotional manipulation, framing bias, and sensationalism in news articles.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sidebar-divider"></div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="padding: 0 4px;">
        <div style="font-size: 0.72rem; font-weight: 700; letter-spacing: 2px; text-transform: uppercase; color: rgba(167,139,250,0.7); margin-bottom: 12px;">🔧 Under the Hood</div>
        <div style="display: flex; flex-direction: column; gap: 10px;">
            <div style="display: flex; justify-content: space-between; font-size: 0.82rem;">
                <span style="color: rgba(200,200,240,0.5);">AI Engine</span>
                <span style="font-weight: 600; color: #c4b5fd;">Google Gemini</span>
            </div>
            <div style="display: flex; justify-content: space-between; font-size: 0.82rem;">
                <span style="color: rgba(200,200,240,0.5);">Analysis</span>
                <span style="font-weight: 600; color: #c4b5fd;">3-Axis Bias</span>
            </div>
            <div style="display: flex; justify-content: space-between; font-size: 0.82rem;">
                <span style="color: rgba(200,200,240,0.5);">Version</span>
                <span style="font-weight: 600; color: #c4b5fd;">2.0 Pro</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sidebar-divider"></div>', unsafe_allow_html=True)

    # History section
    st.markdown("""<div style="font-size: 0.72rem; font-weight: 700; letter-spacing: 2px; text-transform: uppercase; color: rgba(167,139,250,0.7); margin-bottom: 10px;">📜 Recent Analyses</div>""", unsafe_allow_html=True)

    if st.session_state.history:
        for h in st.session_state.history[-5:][::-1]:
            hcolor = "#22c55e" if h["score"] < 30 else "#f59e0b" if h["score"] < 70 else "#ef4444"
            st.markdown(f"""
            <div class="history-pill">
                <span style="color: rgba(200,200,240,0.55); max-width: 140px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">{h["text"][:40]}…</span>
                <span class="score-badge" style="background: {hcolor}22; color: {hcolor};">{h["score"]}</span>
            </div>""", unsafe_allow_html=True)
    else:
        st.markdown('<div style="font-size: 0.82rem; color: rgba(200,200,240,0.35); font-style: italic;">No analyses yet.</div>', unsafe_allow_html=True)

    st.markdown('<div class="sidebar-divider"></div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="text-align: center; font-size: 0.7rem; color: rgba(200,200,240,0.25); padding-top: 8px;">
        Built with ❤️ for Promptathon 2026
    </div>
    """, unsafe_allow_html=True)


# --- 7. MAIN CONTENT ---

# Hero
st.markdown('<div class="hero-title">BiasBreaker</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-subtitle">AI‑Powered Media Bias Detection & Neutralization</div>', unsafe_allow_html=True)

# Tabs
tab_analyze, tab_samples, tab_about = st.tabs(["🔍  Analyze", "📰  Sample Articles", "ℹ️  How It Works"])

# ── TAB 1: Analyze ──
with tab_analyze:
    # Load sample article if selected
    default_text = st.session_state.pop("sample_text", "")
    news_input = st.text_area(
        "Paste a news article or paragraph",
        value=default_text,
        height=180,
        placeholder="Drop any article here — political, tech, sports — and let AI reveal hidden bias…",
        label_visibility="collapsed",
    )

    col_btn1, col_btn2, col_btn3 = st.columns([1, 2, 1])
    with col_btn2:
        analyze_clicked = st.button("⚡  Analyze for Bias", type="primary", use_container_width=True)

    if analyze_clicked:
        if news_input.strip():
            with st.spinner(""):
                # Custom spinner overlay
                st.markdown("""
                <div style="text-align:center; padding: 30px 0; animation: fadeInUp 0.4s ease;">
                    <div style="font-size: 2.2rem; margin-bottom: 8px; animation: pulse 1.5s infinite;">🔍</div>
                    <div style="font-family: 'Inter', sans-serif; font-size: 0.9rem; color: rgba(200,200,240,0.6); letter-spacing: 2px;">
                        ANALYZING BIAS PATTERNS…
                    </div>
                </div>
                <style>@keyframes pulse { 0%,100%{transform:scale(1)} 50%{transform:scale(1.15)} }</style>
                """, unsafe_allow_html=True)
                result = analyze_bias(news_input)
                st.session_state.result = result
                st.session_state.history.append({
                    "text": news_input,
                    "score": result.get("bias_score", 0),
                })

            result = st.session_state.result
            score = result.get("bias_score", 0)
            level = result.get("bias_level", "Unknown")
            bias_types = result.get("bias_types", {})

            # ── Results Layout ──
            st.markdown("<div style='height: 16px'></div>", unsafe_allow_html=True)

            r_col1, r_col2 = st.columns([2, 3], gap="large")

            # LEFT — Gauge + Metrics
            with r_col1:
                st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                st.markdown(render_gauge(score), unsafe_allow_html=True)

                # Bias type breakdown tiles
                framing = bias_types.get("framing", 0)
                sensationalism = bias_types.get("sensationalism", 0)
                omission = bias_types.get("omission", 0)

                f_color = "#22c55e" if framing < 30 else "#f59e0b" if framing < 70 else "#ef4444"
                s_color = "#22c55e" if sensationalism < 30 else "#f59e0b" if sensationalism < 70 else "#ef4444"
                o_color = "#22c55e" if omission < 30 else "#f59e0b" if omission < 70 else "#ef4444"

                st.markdown(f"""
                <div class="metric-row">
                    <div class="metric-tile">
                        <div class="label">Framing</div>
                        <div class="value" style="color:{f_color}">{framing}</div>
                    </div>
                    <div class="metric-tile">
                        <div class="label">Sensation</div>
                        <div class="value" style="color:{s_color}">{sensationalism}</div>
                    </div>
                    <div class="metric-tile">
                        <div class="label">Omission</div>
                        <div class="value" style="color:{o_color}">{omission}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)

            # RIGHT — Details
            with r_col2:
                # Indicators
                indicators = result.get("indicators", [])
                if indicators:
                    st.markdown('<div class="section-title">🚩 Detected Bias Triggers</div>', unsafe_allow_html=True)
                    badges_html = '<div class="badge-row">' + "".join(
                        f'<span class="badge">⚠ {item}</span>' for item in indicators
                    ) + '</div>'
                    st.markdown(badges_html, unsafe_allow_html=True)

                # Explanation
                explanation = result.get("explanation", "")
                if explanation:
                    st.markdown('<div class="section-title" style="margin-top: 20px;">📝 AI Analysis</div>', unsafe_allow_html=True)
                    st.markdown(f'<div class="explanation-box">{explanation}</div>', unsafe_allow_html=True)

                # Neutral Rewrite
                rewrite = result.get("neutral_rewrite", "")
                if rewrite:
                    st.markdown('<div class="section-title" style="margin-top: 24px;">⚖️ Neutral Rewrite</div>', unsafe_allow_html=True)
                    st.markdown(f'<div class="rewrite-card"><p>{rewrite}</p></div>', unsafe_allow_html=True)

            # Download & share row
            st.markdown("<div style='height: 20px'></div>", unsafe_allow_html=True)
            dl1, dl2, dl3 = st.columns([1, 2, 1])
            with dl2:
                report_text = (
                    f"═══════════════════════════════════════\n"
                    f"       BIASBREAKER — BIAS REPORT\n"
                    f"═══════════════════════════════════════\n\n"
                    f"Bias Score  : {score}/100 ({level})\n"
                    f"Framing     : {bias_types.get('framing','N/A')}/100\n"
                    f"Sensational : {bias_types.get('sensationalism','N/A')}/100\n"
                    f"Omission    : {bias_types.get('omission','N/A')}/100\n\n"
                    f"─── Triggers ───\n"
                    + "\n".join(f" • {i}" for i in indicators) +
                    f"\n\n─── Analysis ───\n{explanation}\n\n"
                    f"─── Original Text ───\n{news_input}\n\n"
                    f"─── Neutral Rewrite ───\n{rewrite}\n"
                )
                st.download_button(
                    label="📥  Download Full Report",
                    data=report_text,
                    file_name="biasbreaker_report.txt",
                    mime="text/plain",
                    use_container_width=True,
                )
        else:
            st.markdown("""
            <div style="text-align:center; padding: 20px; animation: fadeInUp 0.3s ease;">
                <div style="font-size: 1.5rem; margin-bottom: 6px;">✍️</div>
                <div style="font-family: 'Inter', sans-serif; font-size: 0.9rem; color: rgba(245,158,11,0.8);">
                    Please paste an article to analyze
                </div>
            </div>
            """, unsafe_allow_html=True)


# ── TAB 2: Sample Articles ──
with tab_samples:
    st.markdown("""
    <div style="text-align: center; margin-bottom: 24px;">
        <div style="font-family: 'Inter', sans-serif; font-size: 1rem; color: rgba(200,200,240,0.55);">
            Select a pre-loaded article to see BiasBreaker in action
        </div>
    </div>
    """, unsafe_allow_html=True)

    sample_cols = st.columns(len(SAMPLE_ARTICLES))
    for idx, (title, text) in enumerate(SAMPLE_ARTICLES.items()):
        with sample_cols[idx]:
            st.markdown(f"""
            <div class="sample-card">
                <div class="tag">{title}</div>
                <div class="snippet">{text[:110]}…</div>
            </div>
            """, unsafe_allow_html=True)
            if st.button(f"Use This →", key=f"sample_{idx}", use_container_width=True):
                st.session_state["sample_text"] = text
                st.rerun()


# ── TAB 3: How It Works ──
with tab_about:
    st.markdown("<div style='height: 16px'></div>", unsafe_allow_html=True)

    how_cols = st.columns(3, gap="large")
    steps = [
        ("📋", "1. Paste", "Drop any news article, tweet, or paragraph into the analysis box."),
        ("🧠", "2. AI Analyzes", "Google Gemini scans for framing, sensationalism & omission across 3 bias axes."),
        ("⚖️", "3. Get Results", "Receive a bias score, detailed breakdown, highlighted triggers & a neutral rewrite."),
    ]
    for col, (icon, title, desc) in zip(how_cols, steps):
        with col:
            st.markdown(f"""
            <div class="glass-card" style="text-align: center; min-height: 220px;">
                <div style="font-size: 2.8rem; margin-bottom: 14px;">{icon}</div>
                <div style="font-family: 'Inter', sans-serif; font-size: 1.1rem; font-weight: 700; color: #c4b5fd; margin-bottom: 10px;">{title}</div>
                <div style="font-family: 'Inter', sans-serif; font-size: 0.88rem; line-height: 1.6; color: rgba(200,200,240,0.6);">{desc}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<div style='height: 20px'></div>", unsafe_allow_html=True)

    # Feature highlights
    st.markdown('<div class="section-title" style="justify-content: center;">✨ Key Features</div>', unsafe_allow_html=True)
    feat_cols = st.columns(4, gap="medium")
    features = [
        ("🎯", "3-Axis Detection", "Framing, sensationalism & omission"),
        ("📊", "Visual Gauge", "Animated score visualization"),
        ("✏️", "Auto-Rewrite", "AI-generated neutral version"),
        ("📥", "Export Report", "Download detailed analysis"),
    ]
    for col, (icon, title, desc) in zip(feat_cols, features):
        with col:
            st.markdown(f"""
            <div class="glass-card" style="text-align: center; padding: 20px 14px;">
                <div style="font-size: 1.8rem; margin-bottom: 8px;">{icon}</div>
                <div style="font-family: 'Inter', sans-serif; font-size: 0.88rem; font-weight: 700; color: #e0e0f0; margin-bottom: 4px;">{title}</div>
                <div style="font-family: 'Inter', sans-serif; font-size: 0.75rem; color: rgba(200,200,240,0.45);">{desc}</div>
            </div>
            """, unsafe_allow_html=True)


# ── Footer Stats ──
st.markdown("""
<div class="stat-footer">
    <div class="stat"><div class="num">3</div><div class="desc">Bias Axes</div></div>
    <div class="stat"><div class="num">AI</div><div class="desc">Powered by Gemini</div></div>
    <div class="stat"><div class="num">∞</div><div class="desc">Articles Analyzed</div></div>
    <div class="stat"><div class="num">100%</div><div class="desc">Free & Open</div></div>
</div>
<div style="text-align: center; padding: 16px 0 30px 0; font-family: 'Inter', sans-serif; font-size: 0.72rem; color: rgba(200,200,240,0.2); letter-spacing: 2px;">
    BIASBREAKER v2.0 — PROMPTATHON 2026
</div>
""", unsafe_allow_html=True)