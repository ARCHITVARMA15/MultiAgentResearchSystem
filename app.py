import streamlit as st
import re
from agents import build_search_agent, build_reader_agent, writer_chain, critic_chain

st.set_page_config(
    page_title="ResearchMind AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif !important; }

#MainMenu, footer, header { visibility: hidden; }

.block-container { padding-top: 2rem !important; max-width: 1100px; }

/* ── Header ── */
.app-header {
    text-align: center;
    padding: 2.5rem 0 2rem 0;
    border-bottom: 1px solid rgba(79,142,247,0.18);
    margin-bottom: 2.5rem;
}
.app-title {
    font-size: 2.8rem;
    font-weight: 800;
    background: linear-gradient(130deg, #4f8ef7 0%, #a78bfa 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    letter-spacing: -1px;
    margin-bottom: 0.4rem;
}
.app-subtitle {
    color: #6b7fa3;
    font-size: 1rem;
    font-weight: 400;
    letter-spacing: 0.4px;
}
.badge {
    display: inline-block;
    background: rgba(79,142,247,0.12);
    color: #4f8ef7;
    border: 1px solid rgba(79,142,247,0.3);
    border-radius: 999px;
    padding: 0.2rem 0.9rem;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    margin-bottom: 1rem;
}

/* ── Step cards ── */
.steps-row {
    display: flex;
    gap: 10px;
    margin: 0.5rem 0 2rem 0;
}
.step-card {
    flex: 1;
    border-radius: 14px;
    padding: 1.2rem 0.8rem;
    text-align: center;
    transition: all 0.35s ease;
    border: 1px solid rgba(79,142,247,0.15);
    background: rgba(15,22,41,0.7);
}
.step-card.running {
    border-color: #4f8ef7;
    background: rgba(79,142,247,0.07);
    box-shadow: 0 0 22px rgba(79,142,247,0.18);
}
.step-card.done {
    border-color: #10b981;
    background: rgba(16,185,129,0.06);
}
.step-icon { font-size: 1.7rem; margin-bottom: 0.35rem; }
.step-label { color: #e2e8f0; font-size: 0.88rem; font-weight: 600; margin-bottom: 0.15rem; }
.step-desc  { color: #4b5e80; font-size: 0.7rem; margin-bottom: 0.55rem; }
.step-badge-pending { color: #4b5e80; font-size: 0.75rem; font-weight: 500; }
.step-badge-running { color: #4f8ef7; font-size: 0.75rem; font-weight: 600; }
.step-badge-done    { color: #10b981; font-size: 0.75rem; font-weight: 600; }

/* ── Connector arrow ── */
.step-arrow { color: #2a3a5c; font-size: 1.1rem; align-self: center; margin-top: -1rem; }

/* ── Section header ── */
.section-eyebrow {
    color: #4f8ef7;
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 2.5px;
    margin-bottom: 0.4rem;
}
.section-heading {
    color: #e2e8f0;
    font-size: 1.6rem;
    font-weight: 700;
    margin-bottom: 1.5rem;
}

/* ── Score card ── */
.score-card {
    border-radius: 16px;
    padding: 2rem 1.5rem;
    text-align: center;
    height: 100%;
}
.score-eyebrow { color: #6b7fa3; font-size: 0.72rem; text-transform: uppercase; letter-spacing: 2px; margin-bottom: 0.8rem; }
.score-value   { font-size: 5rem; font-weight: 800; line-height: 1; }
.score-denom   { color: #6b7fa3; font-size: 1.1rem; margin-top: 0.2rem; }

/* ── Download button override ── */
.stDownloadButton > button {
    background: rgba(79,142,247,0.1) !important;
    color: #4f8ef7 !important;
    border: 1px solid rgba(79,142,247,0.35) !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
}
.stDownloadButton > button:hover {
    background: rgba(79,142,247,0.2) !important;
}

/* ── Primary button ── */
.stButton > button[kind="primary"] {
    background: linear-gradient(130deg, #4f8ef7 0%, #7c66f5 100%) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    letter-spacing: 0.3px !important;
    transition: all 0.2s ease !important;
}
.stButton > button[kind="primary"]:hover {
    box-shadow: 0 6px 24px rgba(79,142,247,0.45) !important;
    transform: translateY(-1px) !important;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    border-bottom: 1px solid rgba(79,142,247,0.15) !important;
    background: transparent !important;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px 8px 0 0 !important;
    padding: 0.6rem 1.2rem !important;
    font-weight: 500 !important;
    color: #6b7fa3 !important;
}
.stTabs [aria-selected="true"] {
    color: #4f8ef7 !important;
    border-bottom: 2px solid #4f8ef7 !important;
    background: rgba(79,142,247,0.07) !important;
}

/* ── Expander ── */
.streamlit-expanderHeader { font-weight: 600 !important; }

/* ── Divider ── */
hr { border-color: rgba(79,142,247,0.12) !important; }
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)


# ── Helpers ──────────────────────────────────────────────────────────────────

def _step_html(icon, label, desc, status):
    cls = f"step-card {status}"
    if status == "done":
        badge = '<span class="step-badge-done">✓ Complete</span>'
    elif status == "running":
        badge = '<span class="step-badge-running">⚡ Running…</span>'
    else:
        badge = '<span class="step-badge-pending">○ Pending</span>'
    return f"""
    <div class="{cls}">
        <div class="step-icon">{icon}</div>
        <div class="step-label">{label}</div>
        <div class="step-desc">{desc}</div>
        {badge}
    </div>"""


def render_steps(s0, s1, s2, s3):
    steps = [
        ("🔍", "Web Search",   "Scanning the web",       s0),
        ("📖", "Deep Read",    "Scraping top source",     s1),
        ("✍️",  "Write Report", "Drafting the report",    s2),
        ("🎯", "Peer Review",  "Critic evaluating",       s3),
    ]
    html = '<div class="steps-row">'
    for i, (icon, label, desc, status) in enumerate(steps):
        html += _step_html(icon, label, desc, status)
        if i < 3:
            html += '<div class="step-arrow">›</div>'
    html += "</div>"
    return html


def extract_score(feedback: str):
    m = re.search(r"Score:\s*(\d+(?:\.\d+)?)\s*/\s*10", feedback, re.IGNORECASE)
    return float(m.group(1)) if m else None


def score_color(score):
    if score >= 7:
        return "#10b981"
    if score >= 5:
        return "#f59e0b"
    return "#ef4444"


# ── Session state ─────────────────────────────────────────────────────────────

for key, default in [("results", None), ("topic_used", "")]:
    if key not in st.session_state:
        st.session_state[key] = default


# ── Header ────────────────────────────────────────────────────────────────────

st.markdown("""
<div class="app-header">
    <div class="badge">Multi-Agent AI System</div>
    <div class="app-title">🧠 ResearchMind AI</div>
    <div class="app-subtitle">Search · Scrape · Write · Critique — powered by Groq &amp; LangChain</div>
</div>
""", unsafe_allow_html=True)


# ── Input ─────────────────────────────────────────────────────────────────────

_, mid, _ = st.columns([1, 5, 1])
with mid:
    topic = st.text_input(
        "Research Topic",
        placeholder="e.g.  Impact of AI on global healthcare systems in 2025",
        label_visibility="collapsed",
    )
    run_btn = st.button("🚀  Run Research Pipeline", type="primary", use_container_width=True)

st.markdown("<hr>", unsafe_allow_html=True)


# ── Pipeline execution ────────────────────────────────────────────────────────

if run_btn and topic.strip():
    st.session_state.results = None
    state = {}
    step_slot = st.empty()

    # Step 1 — Search
    step_slot.markdown(render_steps("running","pending","pending","pending"), unsafe_allow_html=True)
    with st.spinner("Step 1 of 4 · Search Agent scanning the web…"):
        search_agent = build_search_agent()
        search_result = search_agent.invoke({
            "messages": [("user", f"Find recent, reliable and detailed information about: {topic}")]
        })
        state["search_results"] = search_result["messages"][-1].content

    # Step 2 — Scrape
    step_slot.markdown(render_steps("done","running","pending","pending"), unsafe_allow_html=True)
    with st.spinner("Step 2 of 4 · Reader Agent scraping top source…"):
        reader_agent = build_reader_agent()
        reader_result = reader_agent.invoke({
            "messages": [("user",
                f"Based on the following search results about '{topic}', "
                f"pick the most relevant URL and scrape it for deeper content.\n\n"
                f"Search Results:\n{state['search_results'][:800]}"
            )]
        })
        state["scraped_content"] = reader_result["messages"][-1].content

    # Step 3 — Write
    step_slot.markdown(render_steps("done","done","running","pending"), unsafe_allow_html=True)
    with st.spinner("Step 3 of 4 · Writer drafting the report…"):
        research_combined = (
            f"SEARCH RESULTS:\n{state['search_results']}\n\n"
            f"DETAILED SCRAPED CONTENT:\n{state['scraped_content']}"
        )
        state["report"] = writer_chain.invoke({
            "topic": topic,
            "research": research_combined,
        })

    # Step 4 — Critique
    step_slot.markdown(render_steps("done","done","done","running"), unsafe_allow_html=True)
    with st.spinner("Step 4 of 4 · Critic Agent reviewing the report…"):
        state["feedback"] = critic_chain.invoke({"report": state["report"]})

    # All done
    step_slot.markdown(render_steps("done","done","done","done"), unsafe_allow_html=True)
    st.session_state.results = state
    st.session_state.topic_used = topic
    st.success("✅  Research complete! Scroll down to view your report.")

elif run_btn:
    st.warning("Please enter a research topic first.")


# ── Results ───────────────────────────────────────────────────────────────────

if st.session_state.results:
    results = st.session_state.results
    topic_used = st.session_state.topic_used

    st.markdown(f"""
    <div style="margin: 2rem 0 1.2rem 0;">
        <div class="section-eyebrow">Research Complete</div>
        <div class="section-heading">{topic_used}</div>
    </div>
    """, unsafe_allow_html=True)

    tab_report, tab_critic, tab_raw = st.tabs(
        ["📄  Final Report", "🎯  Critic Review", "🔍  Raw Research Data"]
    )

    with tab_report:
        st.markdown(results["report"])
        st.markdown("<br>", unsafe_allow_html=True)
        st.download_button(
            label="⬇️  Download Report (.txt)",
            data=(
                f"RESEARCH REPORT: {topic_used}\n{'='*60}\n\n"
                f"{results['report']}\n\n"
                f"{'='*60}\nCRITIC REVIEW\n{'='*60}\n\n"
                f"{results['feedback']}"
            ),
            file_name=f"research_{topic_used[:40].replace(' ', '_')}.txt",
            mime="text/plain",
        )

    with tab_critic:
        score = extract_score(results["feedback"])
        col_score, col_feedback = st.columns([1, 3], gap="large")

        with col_score:
            if score is not None:
                clr = score_color(score)
                st.markdown(f"""
                <div class="score-card" style="border: 1px solid {clr}40; background: {clr}09;">
                    <div class="score-eyebrow">Report Score</div>
                    <div class="score-value" style="color:{clr};">{score}</div>
                    <div class="score-denom">/ 10</div>
                </div>
                """, unsafe_allow_html=True)

        with col_feedback:
            st.markdown(results["feedback"])

    with tab_raw:
        with st.expander("🔎  Search Agent Output", expanded=False):
            st.text(results["search_results"])
        with st.expander("📰  Scraped Web Content", expanded=False):
            st.text(results["scraped_content"])






# import streamlit as st
# import time
# from agents import build_reader_agent, build_search_agent, writer_chain, critic_chain

# # ── Page config ──────────────────────────────────────────────────────────────
# st.set_page_config(
#     page_title="ResearchMind · AI Research Agent",
#     page_icon="🔬",
#     layout="wide",
#     initial_sidebar_state="collapsed",
# )

# # ── Custom CSS ────────────────────────────────────────────────────────────────
# st.markdown("""
# <style>
# @import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:wght@300;400;500&family=DM+Sans:ital,wght@0,300;0,400;0,500;1,300&display=swap');

# /* ── Reset & base ── */
# html, body, [class*="css"] {
#     font-family: 'DM Sans', sans-serif;
#     color: #e8e4dc;
# }

# .stApp {
#     background: #0a0a0f;
#     background-image:
#         radial-gradient(ellipse 80% 50% at 20% -10%, rgba(255,140,50,0.12) 0%, transparent 60%),
#         radial-gradient(ellipse 60% 40% at 80% 110%, rgba(255,80,30,0.08) 0%, transparent 55%);
# }

# /* ── Hide default streamlit chrome ── */
# #MainMenu, footer, header { visibility: hidden; }
# .block-container { padding: 2rem 3rem 4rem; max-width: 1200px; }

# /* ── Hero header ── */
# .hero {
#     text-align: center;
#     padding: 3.5rem 0 2.5rem;
#     position: relative;
# }
# .hero-eyebrow {
#     font-family: 'DM Mono', monospace;
#     font-size: 0.7rem;
#     font-weight: 500;
#     letter-spacing: 0.25em;
#     text-transform: uppercase;
#     color: #ff8c32;
#     margin-bottom: 1rem;
#     opacity: 0.9;
# }
# .hero h1 {
#     font-family: 'Syne', sans-serif;
#     font-size: clamp(2.8rem, 6vw, 5rem);
#     font-weight: 800;
#     line-height: 1.0;
#     letter-spacing: -0.03em;
#     color: #f0ebe0;
#     margin: 0 0 1rem;
# }
# .hero h1 span {
#     color: #ff8c32;
# }
# .hero-sub {
#     font-size: 1.05rem;
#     font-weight: 300;
#     color: #a09890;
#     max-width: 520px;
#     margin: 0 auto;
#     line-height: 1.65;
# }

# /* ── Divider ── */
# .divider {
#     height: 1px;
#     background: linear-gradient(90deg, transparent, rgba(255,140,50,0.3), transparent);
#     margin: 2rem 0;
# }

# /* ── Input card ── */
# .input-card {
#     background: rgba(255,255,255,0.03);
#     border: 1px solid rgba(255,140,50,0.15);
#     border-radius: 16px;
#     padding: 2rem 2.5rem;
#     margin-bottom: 2rem;
#     backdrop-filter: blur(8px);
# }

# /* ── Streamlit input overrides ── */
# .stTextInput > div > div > input {
#     background: rgba(255,255,255,0.05) !important;
#     border: 1px solid rgba(255,140,50,0.25) !important;
#     border-radius: 10px !important;
#     color: #f0ebe0 !important;
#     font-family: 'DM Sans', sans-serif !important;
#     font-size: 1rem !important;
#     padding: 0.75rem 1rem !important;
#     transition: border-color 0.2s, box-shadow 0.2s !important;
# }
# .stTextInput > div > div > input:focus {
#     border-color: #ff8c32 !important;
#     box-shadow: 0 0 0 3px rgba(255,140,50,0.12) !important;
# }
# .stTextInput > label {
#     font-family: 'DM Mono', monospace !important;
#     font-size: 0.72rem !important;
#     letter-spacing: 0.15em !important;
#     text-transform: uppercase !important;
#     color: #ff8c32 !important;
#     font-weight: 500 !important;
# }

# /* ── Button ── */
# .stButton > button {
#     background: linear-gradient(135deg, #ff8c32 0%, #ff5a1a 100%) !important;
#     color: #0a0a0f !important;
#     font-family: 'Syne', sans-serif !important;
#     font-weight: 700 !important;
#     font-size: 0.95rem !important;
#     letter-spacing: 0.04em !important;
#     border: none !important;
#     border-radius: 10px !important;
#     padding: 0.7rem 2.2rem !important;
#     cursor: pointer !important;
#     transition: transform 0.15s, box-shadow 0.15s, opacity 0.15s !important;
#     box-shadow: 0 4px 20px rgba(255,140,50,0.3) !important;
#     width: 100%;
# }
# .stButton > button:hover {
#     transform: translateY(-2px) !important;
#     box-shadow: 0 8px 28px rgba(255,140,50,0.4) !important;
#     opacity: 0.95 !important;
# }
# .stButton > button:active {
#     transform: translateY(0) !important;
# }

# /* ── Pipeline step cards ── */
# .step-card {
#     background: rgba(255,255,255,0.03);
#     border: 1px solid rgba(255,255,255,0.07);
#     border-radius: 14px;
#     padding: 1.5rem 1.8rem;
#     margin-bottom: 1.2rem;
#     position: relative;
#     overflow: hidden;
#     transition: border-color 0.3s;
# }
# .step-card.active {
#     border-color: rgba(255,140,50,0.4);
#     background: rgba(255,140,50,0.04);
# }
# .step-card.done {
#     border-color: rgba(80,200,120,0.3);
#     background: rgba(80,200,120,0.03);
# }
# .step-card::before {
#     content: '';
#     position: absolute;
#     left: 0; top: 0; bottom: 0;
#     width: 3px;
#     border-radius: 14px 0 0 14px;
#     background: rgba(255,255,255,0.05);
#     transition: background 0.3s;
# }
# .step-card.active::before { background: #ff8c32; }
# .step-card.done::before   { background: #50c878; }

# .step-header {
#     display: flex;
#     align-items: center;
#     gap: 0.8rem;
#     margin-bottom: 0.3rem;
# }
# .step-num {
#     font-family: 'DM Mono', monospace;
#     font-size: 0.68rem;
#     font-weight: 500;
#     letter-spacing: 0.15em;
#     color: #ff8c32;
#     opacity: 0.7;
# }
# .step-title {
#     font-family: 'Syne', sans-serif;
#     font-size: 0.95rem;
#     font-weight: 700;
#     color: #f0ebe0;
# }
# .step-status {
#     margin-left: auto;
#     font-family: 'DM Mono', monospace;
#     font-size: 0.68rem;
#     letter-spacing: 0.1em;
# }
# .status-waiting  { color: #555; }
# .status-running  { color: #ff8c32; }
# .status-done     { color: #50c878; }

# /* ── Result panels ── */
# .result-panel {
#     background: rgba(255,255,255,0.025);
#     border: 1px solid rgba(255,255,255,0.07);
#     border-radius: 14px;
#     padding: 1.8rem 2rem;
#     margin-top: 1rem;
#     margin-bottom: 1.5rem;
# }
# .result-panel-title {
#     font-family: 'DM Mono', monospace;
#     font-size: 0.7rem;
#     font-weight: 500;
#     letter-spacing: 0.2em;
#     text-transform: uppercase;
#     color: #ff8c32;
#     margin-bottom: 1rem;
#     padding-bottom: 0.7rem;
#     border-bottom: 1px solid rgba(255,140,50,0.15);
# }
# .result-content {
#     font-size: 0.92rem;
#     line-height: 1.8;
#     color: #cdc8bf;
#     white-space: pre-wrap;
#     font-family: 'DM Sans', sans-serif;
# }

# /* ── Report & feedback panels ── */
# .report-panel {
#     background: rgba(255,255,255,0.025);
#     border: 1px solid rgba(255,140,50,0.2);
#     border-radius: 16px;
#     padding: 2rem 2.5rem;
#     margin-top: 1rem;
# }
# .feedback-panel {
#     background: rgba(255,255,255,0.025);
#     border: 1px solid rgba(80,200,120,0.2);
#     border-radius: 16px;
#     padding: 2rem 2.5rem;
#     margin-top: 1rem;
# }
# .panel-label {
#     font-family: 'DM Mono', monospace;
#     font-size: 0.7rem;
#     letter-spacing: 0.2em;
#     text-transform: uppercase;
#     margin-bottom: 1.2rem;
#     padding-bottom: 0.7rem;
# }
# .panel-label.orange {
#     color: #ff8c32;
#     border-bottom: 1px solid rgba(255,140,50,0.15);
# }
# .panel-label.green {
#     color: #50c878;
#     border-bottom: 1px solid rgba(80,200,120,0.15);
# }

# /* ── Progress text ── */
# .stSpinner > div { color: #ff8c32 !important; }

# /* ── Expander ── */
# details summary {
#     font-family: 'DM Mono', monospace !important;
#     font-size: 0.75rem !important;
#     color: #a09890 !important;
#     letter-spacing: 0.1em !important;
#     cursor: pointer;
# }

# /* ── Section heading ── */
# .section-heading {
#     font-family: 'Syne', sans-serif;
#     font-size: 1.3rem;
#     font-weight: 700;
#     color: #f0ebe0;
#     margin: 2rem 0 1rem;
# }

# /* ── Toast-style notice ── */
# .notice {
#     font-family: 'DM Mono', monospace;
#     font-size: 0.72rem;
#     color: #605850;
#     text-align: center;
#     margin-top: 3rem;
#     letter-spacing: 0.08em;
# }
# </style>
# """, unsafe_allow_html=True)


# # ── Helper: render a step card ────────────────────────────────────────────────
# def step_card(num: str, title: str, state: str, desc: str = ""):
#     status_map = {
#         "waiting": ("WAITING", "status-waiting"),
#         "running": ("● RUNNING", "status-running"),
#         "done":    ("✓ DONE",   "status-done"),
#     }
#     label, cls = status_map.get(state, ("", ""))
#     card_cls = {"running": "active", "done": "done"}.get(state, "")
#     st.markdown(f"""
#     <div class="step-card {card_cls}">
#         <div class="step-header">
#             <span class="step-num">{num}</span>
#             <span class="step-title">{title}</span>
#             <span class="step-status {cls}">{label}</span>
#         </div>
#         {"<div style='font-size:0.82rem;color:#706860;margin-top:0.3rem;'>"+desc+"</div>" if desc else ""}
#     </div>
#     """, unsafe_allow_html=True)


# # ── Session state init ────────────────────────────────────────────────────────
# for key in ("results", "running", "done"):
#     if key not in st.session_state:
#         st.session_state[key] = {} if key == "results" else False


# # ── Hero ──────────────────────────────────────────────────────────────────────
# st.markdown("""
# <div class="hero">
#     <div class="hero-eyebrow">Multi-Agent AI System</div>
#     <h1>Research<span>Mind</span></h1>
#     <p class="hero-sub">
#         Four specialized AI agents collaborate — searching, scraping, writing,
#         and critiquing — to deliver a polished research report on any topic.
#     </p>
# </div>
# <div class="divider"></div>
# """, unsafe_allow_html=True)


# # ── Layout: input left, pipeline right ───────────────────────────────────────
# col_input, col_spacer, col_pipeline = st.columns([5, 0.5, 4])

# with col_input:
#     st.markdown('<div class="input-card">', unsafe_allow_html=True)
#     topic = st.text_input(
#         "Research Topic",
#         placeholder="e.g. Quantum computing breakthroughs in 2025",
#         key="topic_input",
#         label_visibility="visible",
#     )
#     run_btn = st.button("⚡  Run Research Pipeline", use_container_width=True)
#     st.markdown('</div>', unsafe_allow_html=True)

#     # Example chips
#     st.markdown("""
#     <div style="display:flex;gap:0.5rem;flex-wrap:wrap;margin-bottom:1.5rem;">
#         <span style="font-family:'DM Mono',monospace;font-size:0.68rem;color:#605850;letter-spacing:0.1em;">TRY →</span>
#     """, unsafe_allow_html=True)
#     examples = ["LLM agents 2025", "CRISPR gene editing", "Fusion energy progress"]
#     for ex in examples:
#         st.markdown(f"""
#         <span style="
#             background:rgba(255,255,255,0.04);
#             border:1px solid rgba(255,255,255,0.08);
#             border-radius:6px;
#             padding:0.25rem 0.7rem;
#             font-size:0.75rem;
#             color:#a09890;
#             font-family:'DM Sans',sans-serif;
#             cursor:default;
#         ">{ex}</span>
#         """, unsafe_allow_html=True)
#     st.markdown("</div>", unsafe_allow_html=True)

# with col_pipeline:
#     st.markdown('<div class="section-heading">Pipeline</div>', unsafe_allow_html=True)

#     r = st.session_state.results
#     done = st.session_state.done

#     def s(step):
#         if not r:
#             return "waiting"
#         steps = ["search", "reader", "writer", "critic"]
#         idx = steps.index(step)
#         completed = list(r.keys())
#         # figure out which steps are done
#         if step in r:
#             return "done"
#         # which step is running now (first not in r)
#         if st.session_state.running:
#             for i, k in enumerate(steps):
#                 if k not in r:
#                     return "running" if k == step else "waiting"
#         return "waiting"

#     step_card("01", "Search Agent",  s("search"), "Gathers recent web information")
#     step_card("02", "Reader Agent",  s("reader"), "Scrapes & extracts deep content")
#     step_card("03", "Writer Chain",  s("writer"), "Drafts the full research report")
#     step_card("04", "Critic Chain",  s("critic"), "Reviews & scores the report")


# # ── Run pipeline ──────────────────────────────────────────────────────────────
# if run_btn:
#     if not topic.strip():
#         st.warning("Please enter a research topic first.")
#     else:
#         st.session_state.results = {}
#         st.session_state.running = True
#         st.session_state.done = False
#         st.rerun()

# if st.session_state.running and not st.session_state.done:
#     results = {}
#     topic_val = st.session_state.topic_input

#     # ── Step 1: Search ──
#     with st.spinner("🔍  Search Agent is working…"):
#         search_agent = build_search_agent()
#         sr = search_agent.invoke({
#             "messages": [("user", f"Find recent, reliable and detailed information about: {topic_val}")]
#         })
#         results["search"] = sr["messages"][-1].content
#         st.session_state.results = dict(results)
#     st.rerun() if False else None   # keep inline for now

#     # ── Step 2: Reader ──
#     with st.spinner("📄  Reader Agent is scraping top resources…"):
#         reader_agent = build_reader_agent()
#         rr = reader_agent.invoke({
#             "messages": [("user",
#                 f"Based on the following search results about '{topic_val}', "
#                 f"pick the most relevant URL and scrape it for deeper content.\n\n"
#                 f"Search Results:\n{results['search'][:800]}"
#             )]
#         })
#         results["reader"] = rr["messages"][-1].content
#         st.session_state.results = dict(results)

#     # ── Step 3: Writer ──
#     with st.spinner("✍️  Writer is drafting the report…"):
#         research_combined = (
#             f"SEARCH RESULTS:\n{results['search']}\n\n"
#             f"DETAILED SCRAPED CONTENT:\n{results['reader']}"
#         )
#         results["writer"] = writer_chain.invoke({
#             "topic": topic_val,
#             "research": research_combined
#         })
#         st.session_state.results = dict(results)

#     # ── Step 4: Critic ──
#     with st.spinner("🧐  Critic is reviewing the report…"):
#         results["critic"] = critic_chain.invoke({
#             "report": results["writer"]
#         })
#         st.session_state.results = dict(results)

#     st.session_state.running = False
#     st.session_state.done = True
#     st.rerun()


# # ── Results display ───────────────────────────────────────────────────────────
# r = st.session_state.results

# if r:
#     st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
#     st.markdown('<div class="section-heading">Results</div>', unsafe_allow_html=True)

#     # Raw outputs in expanders
#     if "search" in r:
#         with st.expander("🔍 Search Results (raw)", expanded=False):
#             st.markdown(f'<div class="result-panel"><div class="result-panel-title">Search Agent Output</div>'
#                         f'<div class="result-content">{r["search"]}</div></div>', unsafe_allow_html=True)

#     if "reader" in r:
#         with st.expander("📄 Scraped Content (raw)", expanded=False):
#             st.markdown(f'<div class="result-panel"><div class="result-panel-title">Reader Agent Output</div>'
#                         f'<div class="result-content">{r["reader"]}</div></div>', unsafe_allow_html=True)

#     # Final report
#     if "writer" in r:
#         st.markdown("""
#         <div class="report-panel">
#             <div class="panel-label orange">📝 Final Research Report</div>
#         """, unsafe_allow_html=True)
#         st.markdown(r["writer"])   # render markdown natively
#         st.markdown("</div>", unsafe_allow_html=True)

#         # Download
#         st.download_button(
#             label="⬇  Download Report (.md)",
#             data=r["writer"],
#             file_name=f"research_report_{int(time.time())}.md",
#             mime="text/markdown",
#         )

#     # Critic feedback
#     if "critic" in r:
#         st.markdown("""
#         <div class="feedback-panel">
#             <div class="panel-label green">🧐 Critic Feedback</div>
#         """, unsafe_allow_html=True)
#         st.markdown(r["critic"])
#         st.markdown("</div>", unsafe_allow_html=True)


# # ── Footer ────────────────────────────────────────────────────────────────────
# st.markdown("""
# <div class="notice">
#     ResearchMind · Powered by LangChain multi-agent pipeline · Built with Streamlit
# </div>
# """, unsafe_allow_html=True)