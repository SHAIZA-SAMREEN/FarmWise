
import html
import sys
from pathlib import Path

import streamlit as st


# ============================================================
# PROJECT PATH
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AI Farmer Advisory System",
    page_icon="🌾",
    layout="wide"
)


# ============================================================
# VISUAL THEME
# ============================================================

st.markdown(
    """
    <style>
    :root {
        --forest: #173f32;
        --leaf: #2f7650;
        --mint: #eaf4e9;
        --ink: #20332a;
        --muted: #6a7c70;
        --line: #e3ebe2;
    }

    .stApp {
        background: linear-gradient(180deg, #e9eee7 0%, #f7f8f4 48rem);
        color: var(--ink);
        font-family: 'Segoe UI', 'Helvetica Neue', sans-serif;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    [data-testid="stSidebar"],
    [data-testid="stSidebarCollapsedControl"] {
        display: none;
    }

    .block-container {
        max-width: 1440px;
        padding: 3.5rem 2rem 3rem;
    }

    h1, h2, h3 {
        color: var(--forest);
        font-family: 'Segoe UI', 'Helvetica Neue', sans-serif;
        letter-spacing: -0.035em;
    }

    .landing-shell {
        position: relative;
        overflow: hidden;
        min-height: 590px;
        border: 1px solid rgba(255,255,255,0.78);
        border-radius: 30px;
        background:
            linear-gradient(90deg, rgba(17,47,34,0.83) 0%, rgba(26,62,41,0.68) 43%, rgba(32,65,43,0.13) 100%),
            linear-gradient(180deg, #90b7a0 0%, #d8bd91 51%, #b58b5c 69%, #536a43 70%, #29472f 100%);
        box-shadow: 0 28px 70px rgba(30,55,38,0.2);
        color: #fff;
    }

    .landing-shell:before {
        position: absolute;
        inset: 38% 0 0;
        background:
            radial-gradient(ellipse at 14% 80%, rgba(31,69,39,0.86) 0 23%, transparent 23.5%),
            radial-gradient(ellipse at 78% 75%, rgba(43,78,42,0.72) 0 28%, transparent 28.5%),
            linear-gradient(172deg, transparent 0 40%, rgba(41,69,39,0.25) 41% 48%, transparent 49%),
            repeating-linear-gradient(168deg, transparent 0 22px, rgba(238,206,145,0.16) 23px 25px);
        clip-path: polygon(0 22%, 100% 0, 100% 100%, 0 100%);
        content: "";
        pointer-events: none;
    }

    .crop-illustration {
        position: absolute;
        z-index: 1;
        right: 47%;
        bottom: 0;
        display: flex;
        align-items: flex-end;
        gap: 1.35rem;
        height: 190px;
        opacity: 0.82;
        pointer-events: none;
    }

    .crop-plant {
        position: relative;
        width: 40px;
        height: 120px;
    }

    .crop-plant:nth-child(2) {
        height: 166px;
        transform: scale(1.08);
        transform-origin: bottom;
    }

    .crop-plant:nth-child(3) {
        height: 137px;
        transform: scale(0.92);
        transform-origin: bottom;
    }

    .crop-plant:before {
        position: absolute;
        bottom: 0;
        left: 19px;
        width: 3px;
        height: 100%;
        border-radius: 50%;
        background: linear-gradient(#b4ce7d, #688947);
        content: "";
    }

    .crop-plant i {
        position: absolute;
        z-index: 1;
        width: 24px;
        height: 10px;
        border-radius: 100% 0 100% 0;
        background: linear-gradient(135deg, #c7d98a, #769b4f);
    }

    .crop-plant i:nth-child(1) {
        bottom: 29%;
        left: 1px;
        transform: rotate(14deg);
    }

    .crop-plant i:nth-child(2) {
        bottom: 43%;
        left: 18px;
        transform: rotate(192deg);
    }

    .crop-plant i:nth-child(3) {
        bottom: 59%;
        left: 0;
        transform: rotate(9deg) scale(0.82);
    }

    .crop-plant i:nth-child(4) {
        bottom: 74%;
        left: 17px;
        transform: rotate(194deg) scale(0.72);
    }

    .landing-nav {
        position: absolute;
        z-index: 3;
        top: 16px;
        right: 18px;
        left: 18px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
        min-height: 62px;
        padding: 0.65rem 1.25rem;
        border: 1px solid rgba(255,255,255,0.72);
        border-radius: 18px;
        background: rgba(250,252,248,0.88);
        box-shadow: 0 8px 28px rgba(24,48,32,0.1);
        color: var(--ink);
        backdrop-filter: blur(18px);
    }

    .brand-lockup {
        display: flex;
        align-items: center;
        gap: 0.65rem;
        color: var(--forest);
        font-size: 1rem;
        font-weight: 800;
        white-space: nowrap;
    }

    .brand-mark {
        display: grid;
        width: 34px;
        height: 34px;
        place-items: center;
        border-radius: 50%;
        background: #e3f0de;
        font-size: 1.2rem;
    }

    .nav-links {
        display: flex;
        align-items: center;
        gap: clamp(0.7rem, 2vw, 1.8rem);
    }

    .nav-links a {
        color: #58665c;
        font-size: 0.84rem;
        font-weight: 600;
        text-decoration: none;
    }

    .nav-cta {
        padding: 0.65rem 1.1rem;
        border-radius: 999px;
        background: #72a93f;
        color: white !important;
        font-size: 0.82rem;
        font-weight: 800;
        text-decoration: none;
        white-space: nowrap;
    }

    .landing-content {
        position: relative;
        z-index: 1;
        display: grid;
        grid-template-columns: minmax(0, 1fr) minmax(280px, 0.85fr);
        align-items: center;
        gap: 1rem;
        min-height: 590px;
        padding: 6rem clamp(2rem, 6vw, 5.5rem) 3rem;
    }

    .hero-copy-block {
        max-width: 620px;
        padding: 1.5rem 0 2rem;
    }

    .hero-kicker {
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        margin-bottom: 1.2rem;
        padding: 0.45rem 0.75rem;
        border: 1px solid rgba(237,250,230,0.27);
        border-radius: 999px;
        background: rgba(255,255,255,0.13);
        color: #eff8e6;
        font-size: 0.76rem;
        font-weight: 700;
        letter-spacing: 0.09em;
        text-transform: uppercase;
    }

    .hero-title {
        margin: 0;
        color: #fff;
        font-family: 'Segoe UI', 'Helvetica Neue', sans-serif;
        font-size: clamp(2.8rem, 5vw, 4.6rem);
        font-weight: 750;
        letter-spacing: -0.065em;
        line-height: 1.02;
    }

    .hero-copy {
        max-width: 510px;
        margin: 1.1rem 0 1.5rem;
        color: rgba(255,255,255,0.91);
        font-size: 1.02rem;
        line-height: 1.65;
    }

    .hero-link {
        display: inline-flex;
        align-items: center;
        gap: 0.55rem;
        padding: 0.82rem 1.2rem;
        border-radius: 12px;
        background: #fff;
        box-shadow: 0 8px 24px rgba(17,47,34,0.17);
        color: var(--forest);
        font-size: 0.9rem;
        font-weight: 800;
        text-decoration: none;
        transition: transform 150ms ease;
    }

    .hero-link:hover {
        transform: translateY(-2px);
    }

    .device-stage {
        position: relative;
        display: grid;
        min-height: 460px;
        place-items: center;
        perspective: 1000px;
    }

    .phone {
        width: min(255px, 74%);
        min-height: 430px;
        padding: 8px;
        border: 2px solid rgba(255,255,255,0.83);
        border-radius: 39px;
        background: #18231d;
        box-shadow: 0 26px 55px rgba(14,35,23,0.43);
        transform: rotate(4deg);
    }

    .phone-screen {
        min-height: 410px;
        padding: 1.1rem 0.9rem;
        overflow: hidden;
        border-radius: 30px;
        background: linear-gradient(165deg, #f8fbf5 0%, #eef5e8 100%);
        color: var(--ink);
    }

    .phone-status {
        display: flex;
        justify-content: space-between;
        margin: 0 0 1.3rem;
        color: #31483a;
        font-size: 0.62rem;
        font-weight: 800;
    }

    .phone-brand {
        color: #5c8052;
        font-size: 0.68rem;
        font-weight: 800;
        letter-spacing: 0.06em;
        text-transform: uppercase;
    }

    .phone-title {
        margin: 0.35rem 0 0.25rem;
        color: #1d392b;
        font-size: 1.25rem;
        font-weight: 800;
        letter-spacing: -0.04em;
        line-height: 1.1;
    }

    .phone-subtitle {
        margin-bottom: 1rem;
        color: #687a6b;
        font-size: 0.65rem;
    }

    .phone-tool {
        display: flex;
        align-items: center;
        gap: 0.65rem;
        margin: 0.55rem 0;
        padding: 0.72rem;
        border: 1px solid #e1eadb;
        border-radius: 13px;
        background: #fff;
        color: #253e2e;
        font-size: 0.68rem;
        font-weight: 800;
    }

    .tool-icon {
        display: grid;
        width: 31px;
        height: 31px;
        place-items: center;
        border-radius: 10px;
        background: #e9f3e2;
        font-size: 1rem;
    }

    .phone-note {
        margin-top: 0.9rem;
        padding: 0.8rem;
        border-radius: 14px;
        background: linear-gradient(130deg, #2e6543, #63914f);
        color: white;
        font-size: 0.67rem;
        line-height: 1.5;
    }

    .float-badge {
        position: absolute;
        right: -0.3rem;
        bottom: 4.2rem;
        padding: 0.72rem 0.9rem;
        border: 1px solid rgba(255,255,255,0.8);
        border-radius: 14px;
        background: rgba(255,255,255,0.94);
        box-shadow: 0 12px 30px rgba(16,39,25,0.19);
        color: var(--forest);
        font-size: 0.72rem;
        font-weight: 800;
        transform: rotate(-4deg);
    }

    [data-testid="stTextArea"] textarea,
    [data-testid="stTextInput"] input {
        border-color: var(--line);
        border-radius: 14px;
        background: #fff;
    }

    /* FIX: Textarea placeholder visibility */

    [data-testid="stTextArea"] textarea::placeholder {
        color: #718078 !important;
        opacity: 1 !important;
    }

    [data-testid="stWidgetLabel"] *,
    [data-testid="stFileUploader"] label *,
    [data-testid="stRadio"] label * {
        color: var(--ink) !important;
        opacity: 1 !important;
    }

    [data-testid="stButton"] button {
        min-height: 2.8rem;
        border-radius: 12px;
        font-weight: 700;
        transition: transform 120ms ease, box-shadow 120ms ease;
    }

    [data-testid="stButton"] button:hover {
        transform: translateY(-1px);
        box-shadow: 0 7px 18px rgba(31, 82, 51, 0.12);
    }

    [data-testid="stFileUploader"] section {
        border: 1px dashed #9ab79c;
        border-radius: 18px;
        background: #fbfdf9;
    }

    .leaf-action-card,
    .leaf-safety-card,
    .leaf-chemical-card {
        margin: 0.55rem 0;
        padding: 0.9rem 1.1rem;
        border-radius: 14px;
        line-height: 1.65;
    }

    .leaf-action-card {
        border: 1px solid #c9dfca;
        border-left: 5px solid #39754c;
        background: #edf5ee;
        color: #173f32 !important;
    }

    .leaf-safety-card {
        border: 1px solid #edcf8e;
        border-left: 5px solid #bd8019;
        background: #fff4d6;
        color: #513b11 !important;
    }

    .leaf-chemical-card {
        border: 1px solid #c6d9e6;
        border-left: 5px solid #387393;
        background: #eff6fa;
        color: #17384b !important;
    }

    .leaf-action-card *,
    .leaf-safety-card *,
    .leaf-chemical-card * {
        color: inherit !important;
    }

    .leaf-action-card p,
    .leaf-safety-card p,
    .leaf-chemical-card p {
        margin: 0;
    }

    [data-testid="stMetric"] {
        padding: 1rem 1.2rem;
        border: 1px solid #dfe9dc;
        border-radius: 16px;
        background: linear-gradient(135deg, #f4faf4, #edf5ee);
        box-shadow: inset 0 0 0 1px rgba(35, 68, 43, 0.02);
    }

    [data-testid="stMetricLabel"],
    [data-testid="stMetricLabel"] *,
    [data-testid="stMetricValue"],
    [data-testid="stMetricValue"] * {
        color: var(--forest) !important;
        opacity: 1;
    }

    .st-key-query_analysis [data-testid="stMetric"] {
        border-color: #d6e6d2;
        background: linear-gradient(135deg, #e8f3e5, #f4f7ec);
    }

    .st-key-query_analysis [data-testid="stMetricLabel"],
    .st-key-query_analysis [data-testid="stMetricLabel"] *,
    .st-key-query_analysis [data-testid="stMetricValue"],
    .st-key-query_analysis [data-testid="stMetricValue"] * {
        color: var(--forest) !important;
        opacity: 1;
    }

    div[data-testid="stAlert"] {
        border-radius: 14px;
        border: 1px solid #b9c8bd;
        background: #f0f5f1 !important;
        color: #173f32 !important;
    }

    div[data-testid="stAlert"] *,
    div[data-testid="stAlert"] [data-testid="stMarkdownContainer"],
    div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] p {
        color: #173f32 !important;
        opacity: 1 !important;
    }

    div[data-testid="stAlert"] svg {
        fill: #275c3e !important;
        color: #275c3e !important;
    }

    /* FIX: Custom leaf-analysis success banner */

    .leaf-analysis-ready {
        padding: 1rem 1.2rem;
        margin: 1rem 0;
        border: 1px solid #b9d8bd;
        border-radius: 14px;
        background: #eaf4e9 !important;
        color: #173f32 !important;
        font-weight: 600;
        line-height: 1.6;
    }

    .leaf-analysis-ready * {
        color: #173f32 !important;
        opacity: 1 !important;
    }

    .result-card {
        padding: 1.1rem 1.3rem;
        border: 1px solid #cfdfd1;
        border-radius: 18px;
        background: #fff;
        color: #20332a;
        box-shadow: 0 8px 24px rgba(35, 68, 43, 0.06);
    }

    .result-card p,
    .result-card li {
        color: #20332a !important;
        line-height: 1.65;
    }

    .result-label {
        margin: 0 0 0.25rem;
        color: #496553;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.04em;
        text-transform: uppercase;
    }

    .result-value {
        margin: 0 0 0.8rem;
        color: #173f32 !important;
        font-size: clamp(1.1rem, 2vw, 1.5rem);
        font-weight: 750;
        line-height: 1.35;
        overflow-wrap: anywhere;
    }

    .result-note {
        padding: 0.95rem 1.1rem;
        border: 1px solid #edcf8e;
        border-radius: 14px;
        background: #fff4d6;
        color: #513b11 !important;
        line-height: 1.6;
    }

    .result-note * {
        color: #513b11 !important;
    }

    .result-summary {
        padding: 1.1rem 1.25rem;
        border-left: 4px solid #39754c;
        border-radius: 8px 14px 14px 8px;
        background: #edf5ee;
        color: #20332a !important;
        line-height: 1.7;
        white-space: pre-line;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        border-color: var(--line);
        border-radius: 20px;
        background: rgba(255,255,255,0.82);
        box-shadow: 0 10px 30px rgba(35, 68, 43, 0.045);
    }

    .service-heading {
        padding-top: 2.3rem;
    }

    .service-heading h2 {
        margin-bottom: 0.25rem;
    }

    .eyebrow {
        margin: 0 0 0.3rem;
        color: #739454;
        font-size: 0.74rem;
        font-weight: 800;
        letter-spacing: 0.12em;
        text-transform: uppercase;
    }

    [role="radiogroup"][aria-label="Choose how you want to use the system:"] {
        display: flex;
        gap: 0.35rem;
        padding: 0.35rem !important;
        border: 1px solid var(--line) !important;
        border-radius: 17px !important;
        background: rgba(255,255,255,0.88) !important;
        box-shadow: 0 8px 22px rgba(35, 68, 43, 0.045) !important;
    }

    [role="radiogroup"][aria-label="Choose how you want to use the system:"] button {
        min-height: 2.8rem !important;
        border: 0 !important;
        border-radius: 13px !important;
        background: #eff5ec !important;
        color: var(--forest) !important;
        font-weight: 700 !important;
    }

    [role="radiogroup"][aria-label="Choose how you want to use the system:"] button[aria-checked="true"] {
        background: #39754c !important;
        color: white !important;
        box-shadow: 0 4px 12px rgba(30,80,47,0.18) !important;
    }

    [data-testid="stBaseButton-secondary"] {
        border: 1px solid #dfe9dc !important;
        background: #fff !important;
        color: var(--forest) !important;
    }

    [data-testid="stBaseButton-secondary"]:hover {
        border-color: #8cac72 !important;
        background: #edf5e8 !important;
        color: var(--forest) !important;
    }

    [data-testid="stBaseButton-primary"] {
        border: 1px solid #39754c !important;
        background: #39754c !important;
        color: #fff !important;
    }

    [data-testid="stBaseButton-primary"]:hover {
        border-color: #285d3b !important;
        background: #285d3b !important;
        color: #fff !important;
    }

    [data-testid="stBaseButton-secondary"] p,
    [data-testid="stBaseButton-primary"] p {
        color: inherit !important;
    }

    .how-section {
        padding: 2.5rem 0 1rem;
    }

    .how-section h2 {
        margin: 0 0 0.35rem;
        color: var(--forest);
    }

    .how-intro {
        margin: 0 0 1.25rem;
        color: var(--muted);
    }

    .how-card {
        height: 100%;
        padding: 1.15rem 1.25rem;
        border: 1px solid var(--line);
        border-radius: 16px;
        background: rgba(255,255,255,0.8);
    }

    .how-grid {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 1rem;
    }

    .how-number {
        color: #6d9a53;
        font-size: 0.75rem;
        font-weight: 800;
        letter-spacing: 0.1em;
    }

    .how-card strong {
        display: block;
        margin: 0.45rem 0;
        color: var(--forest);
        font-size: 1rem;
    }

    .how-card span {
        color: var(--muted);
        font-size: 0.86rem;
        line-height: 1.5;
    }

    @media (max-width: 700px) {
        .block-container {
            padding: 3.5rem 0.75rem 2rem;
        }
        .landing-shell {
            min-height: auto;
            border-radius: 22px;
        }
        .landing-nav {
            top: 10px;
            right: 10px;
            left: 10px;
            min-height: 54px;
            padding: 0.5rem 0.7rem;
        }
        .nav-links a:not(.nav-cta) {
            display: none;
        }
        .nav-links a.nav-dashboard {
            display: inline;
        }
        .nav-cta {
            padding: 0.58rem 0.8rem;
            font-size: 0.72rem;
        }
        .landing-content {
            grid-template-columns: 1fr;
            gap: 0;
            min-height: auto;
            padding: 6.5rem 1.3rem 2rem;
        }
        .hero-copy-block {
            padding: 0.5rem 0;
        }
        .hero-title {
            font-size: clamp(2.65rem, 11vw, 3.7rem);
        }
        .device-stage {
            min-height: 390px;
            margin-top: 0.6rem;
        }
        .crop-illustration {
            right: auto;
            left: 0.6rem;
            gap: 0.55rem;
            opacity: 0.6;
            transform: scale(0.72);
            transform-origin: bottom left;
        }
        .phone {
            width: 230px;
            min-height: 375px;
        }
        .phone-screen {
            min-height: 355px;
        }
        .float-badge {
            right: 0;
            bottom: 2rem;
        }
        .service-heading {
            padding-top: 1.5rem;
        }
        .how-grid {
            grid-template-columns: 1fr;
        }
    }
    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# HEADER
# ============================================================

st.markdown(
    """
    <section class="landing-shell">
        <header class="landing-nav">
            <div class="brand-lockup">
                <span class="brand-mark">🌿</span>
                <span>Farmwise AI</span>
            </div>
            <nav class="nav-links" aria-label="Main navigation">
                <a href="#service-area">Advisory</a>
                <a href="#how-it-works">How it works</a>
                <a href="#about">About</a>
                <a class="nav-dashboard" href="/dashboard">Dashboard</a>
                <a class="nav-cta" href="#service-area">Get started</a>
            </nav>
        </header>
        <div class="landing-content">
            <div class="hero-copy-block">
                <div class="hero-kicker">✦ AI-powered farming support</div>
                <h1 class="hero-title">Grow smarter with AI-powered farming.</h1>
                <p class="hero-copy">
                    Get clear crop guidance and spot leaf health concerns with
                    practical, farmer-friendly tools.
                </p>
                <a class="hero-link" href="#service-area">Explore your farm tools <span>→</span></a>
            </div>
            <div class="device-stage" aria-hidden="true">
                <div class="phone">
                    <div class="phone-screen">
                        <div class="phone-status"><span>9:41</span><span>● ● ●</span></div>
                        <div class="phone-brand">Farmwise AI</div>
                        <div class="phone-title">Hello, farmer 👋</div>
                        <div class="phone-subtitle">What would you like help with today?</div>
                        <div class="phone-tool"><span class="tool-icon">💬</span><span>Ask a crop question</span></div>
                        <div class="phone-tool"><span class="tool-icon">📷</span><span>Check a leaf photo</span></div>
                        <div class="phone-note"><strong>Advice for your field</strong><br/>Simple steps to help you make informed crop decisions.</div>
                    </div>
                </div>
                <div class="float-badge">🌱&nbsp; Support for every growing season</div>
            </div>
        </div>
        <div class="crop-illustration" aria-hidden="true">
            <div class="crop-plant"><i></i><i></i><i></i><i></i></div>
            <div class="crop-plant"><i></i><i></i><i></i><i></i></div>
            <div class="crop-plant"><i></i><i></i><i></i><i></i></div>
        </div>
    </section>
    """,
    unsafe_allow_html=True
)


# ============================================================
# INPUT MODE
# ============================================================

st.markdown(
    """
    <section id="service-area" class="service-heading">
        <p class="eyebrow">YOUR FARM SUPPORT</p>
        <h2>What can we help with?</h2>
        <p class="how-intro">Choose a tool to get started. It only takes a moment.</p>
    </section>
    """,
    unsafe_allow_html=True
)

input_mode = st.segmented_control(
    "Choose how you want to use the system:",
    [
        "💬 Ask a question",
        "🩺 Check a leaf"
    ],
    default="💬 Ask a question",
    key="service_mode",
    label_visibility="collapsed",
    width="stretch"
)


# ============================================================
# TEXT QUERY MODE
# ============================================================

if input_mode == "💬 Ask a question":

    with st.container(border=True):
        st.subheader("Ask your farming question")
        st.caption(
            "Include the crop, symptoms, and when the issue started "
            "for a more useful response."
        )

        example_queries = {
            "🐛 Pest control": "How can I control aphids in sugarcane?",
            "🍃 Leaf symptoms": "My tomato leaves are yellowing. What should I check?",
            "💧 Irrigation": "How often should I water young chilli plants?",
        }

        prompt_columns = st.columns(len(example_queries))
        for column, (label, example) in zip(prompt_columns, example_queries.items()):
            with column:
                if st.button(
                    label,
                    key=f"example_{label}",
                    use_container_width=True
                ):
                    st.session_state["farmer_query"] = example

        query = st.text_area(
            "Enter your question:",
            placeholder=(
                "For example: My tomato leaves have yellow spots. What could be causing them?"
            ),
            height=130,
            key="farmer_query"
        )
        st.caption(
            "Gemini writes a fresh response to your question instead of "
            "copying a stored dataset answer. Your question is sent to "
            "Google Gemini for processing."
        )

        submit_query = st.button(
            "Get my advisory  →",
            type="primary",
            use_container_width=True
        )

    if submit_query:

        if not query.strip():

            st.warning(
                "Please enter a farmer question."
            )

        else:

            with st.spinner(
                "Preparing a tailored agricultural response..."
            ):

                try:
                    from src.advisory.gemini_advisor import (
                        generate_text_advisory,
                    )

                    result = generate_text_advisory(query.strip())
                    st.success(
                        "Your personalized response is ready."
                    )

                    st.subheader("🌱 Your agricultural guidance")
                    st.markdown(
                        f'<div class="result-summary">'
                        f'{html.escape(result.get("summary", "No summary was returned."))}'
                        "</div>",
                        unsafe_allow_html=True,
                    )

                    recommendations = result.get("recommendations", [])
                    if recommendations:
                        st.markdown("#### What you can do")
                        for step in recommendations:
                            st.markdown(f"- {step}")

                    precautions = result.get("precautions", [])
                    if precautions:
                        st.markdown("#### Keep in mind")
                        for precaution in precautions:
                            st.markdown(f"- {precaution}")

                    follow_up_questions = result.get(
                        "follow_up_questions", []
                    )
                    if follow_up_questions:
                        st.markdown("#### A few details would help")
                        for follow_up in follow_up_questions:
                            st.markdown(f"- {follow_up}")

                    limitations = result.get("limitations", "")
                    if limitations:
                        st.caption(limitations)

                except Exception as e:

                    st.error(
                        f"Could not prepare an answer: {e}"
                    )


# ============================================================
# IMAGE MODE
# ============================================================

elif input_mode == "🩺 Check a leaf":

    with st.container(border=True):
        st.subheader("Check a crop leaf")
        st.write(
            "Upload or take a clear, well-lit photo. Gemini will identify "
            "the plant when possible, describe visible symptoms, and suggest "
            "practical next steps."
        )
        st.caption(
            "Image diagnosis is uncertain from a photo alone. The assistant "
            "will say when it cannot identify the plant or diagnose a cause. "
            "The photo is sent to Google Gemini for analysis."
        )

        image_source = st.radio(
            "How would you like to provide the leaf photo?",
            ["Upload a photo", "Take a photo"],
            horizontal=True,
            label_visibility="collapsed",
            key="leaf_image_source",
        )
        if image_source == "Upload a photo":
            uploaded_image = st.file_uploader(
                "Choose a leaf photo",
                type=["jpg", "jpeg", "png", "webp"],
                help="JPG, PNG, or WEBP images up to 15 MB.",
            )
        else:
            uploaded_image = st.camera_input(
                "Take a crop photo",
                help="Capture a clear, well-lit image of the affected crop.",
            )

    if uploaded_image is not None:

        preview_col, tips_col = st.columns([1.15, 0.85])
        with preview_col:
            st.image(
                uploaded_image,
                caption="Photo ready for analysis",
                use_container_width=True
            )

        with tips_col:
            with st.container(border=True):
                st.markdown("#### Get a clearer result")
                st.markdown(
                    "- Use natural light\n"
                    "- Keep the leaf in focus\n"
                    "- Include the full affected area\n"
                    "- Avoid busy backgrounds"
                )

        st.text_area(
            "Optional: crop, location, and what changed",
            placeholder="For example: hibiscus, leaves developed spots after heavy rain.",
            key="leaf_observations",
            height=90,
        )

        # --------------------------------------------------------
        # Analysis button
        # --------------------------------------------------------

        if st.button(
            "Analyze this leaf  →",
            type="primary",
            use_container_width=True
        ):

            try:

                from src.advisory.gemini_advisor import generate_leaf_analysis

                with st.spinner(
                    "Identifying the leaf and checking visible symptoms..."
                ):
                    result = generate_leaf_analysis(
                        image_bytes=uploaded_image.getvalue(),
                        mime_type=uploaded_image.type,
                        question=st.session_state.get(
                            "leaf_observations", ""
                        ),
                    )

                # FIX: Readable custom success banner

                st.markdown(
                    '<div class="leaf-analysis-ready">'
                    'Image analysis is ready. Treat it as a first check, '
                    'not a confirmed diagnosis.'
                    '</div>',
                    unsafe_allow_html=True
                )

                plant_col, disease_col, confidence_col = st.columns(3)
                with plant_col:
                    with st.container(border=True):
                        st.markdown(
                            '<p class="result-label">Plant / leaf</p>',
                            unsafe_allow_html=True,
                        )
                        st.markdown(
                            f'<p class="result-value">'
                            f'{html.escape(result["plant_identification"])}</p>',
                            unsafe_allow_html=True,
                        )

                with disease_col:
                    with st.container(border=True):
                        st.markdown(
                            '<p class="result-label">Likely condition</p>',
                            unsafe_allow_html=True,
                        )
                        st.markdown(
                            f'<p class="result-value">'
                            f'{html.escape(result["condition"])}</p>',
                            unsafe_allow_html=True,
                        )

                with confidence_col:
                    with st.container(border=True):
                        st.markdown(
                            '<p class="result-label">Confidence (estimated)</p>',
                            unsafe_allow_html=True,
                        )
                        st.markdown(
                            f'<p class="result-value">'
                            f'{html.escape(result["confidence"])}</p>',
                            unsafe_allow_html=True,
                        )

                st.subheader("🔎 Visible signs")
                visual_signs = result.get("visual_signs", [])
                if visual_signs:
                    for sign in visual_signs:
                        st.markdown(f"- {sign}")
                else:
                    st.write("No clear symptoms could be confirmed from the photo.")

                st.subheader("🌿 Recommended measures")
                treatment_steps = result.get("treatment_steps", [])
                if treatment_steps:
                    for step_number, step in enumerate(treatment_steps, start=1):
                        st.markdown(
                            f'<div class="leaf-action-card">'
                            f'<strong>Step {step_number}</strong><p>'
                            f'{html.escape(step)}</p></div>',
                            unsafe_allow_html=True,
                        )
                else:
                    st.markdown(
                        '<div class="leaf-safety-card">'
                        "No treatment could be recommended from this image "
                        "alone. Confirm the cause before applying treatment."
                        "</div>",
                        unsafe_allow_html=True,
                    )

                st.markdown("#### Pesticide / chemical guidance")
                chemical_guidance = result.get("chemical_guidance") or ""
                chemical_guidance = str(chemical_guidance).strip()
                if not chemical_guidance:
                    chemical_guidance = (
                        "No pesticide recommendation can be made from this "
                        "photo alone. Confirm the cause with a local "
                        "agricultural expert before spraying."
                    )
                st.markdown(
                    f'<div class="leaf-chemical-card">'
                    f'{html.escape(chemical_guidance)}<br><br>'
                    "<strong>Always:</strong> use only products registered "
                    "locally for this crop and problem, follow the product "
                    "label and protective-equipment instructions, and never "
                    "guess an application rate."
                    "</div>",
                    unsafe_allow_html=True,
                )

                precautions = result.get("precautions", [])
                if precautions:
                    st.markdown("#### Safety and prevention")
                    for precaution in precautions:
                        st.markdown(
                            f'<div class="leaf-safety-card">'
                            f'<strong>Important:</strong> '
                            f'{html.escape(precaution)}</div>',
                            unsafe_allow_html=True,
                        )

                if result.get("when_to_seek_help"):
                    st.markdown("#### When to get an in-person diagnosis")
                    st.markdown(
                        f'<div class="leaf-safety-card">'
                        f'<strong>Get help:</strong> '
                        f'{html.escape(result["when_to_seek_help"])}</div>',
                        unsafe_allow_html=True,
                    )

                if result.get("limitations"):
                    st.markdown(
                        f'<div class="result-note"><strong>Note:</strong> '
                        f'{html.escape(result["limitations"])}</div>',
                        unsafe_allow_html=True,
                    )

            except Exception as e:

                st.error(f"The image could not be analyzed: {e}")


# ============================================================
# HOW IT WORKS
# ============================================================

st.markdown(
    """
    <section id="how-it-works" class="how-section">
        <p class="eyebrow">SIMPLE AND PRACTICAL</p>
        <h2>From question to next step</h2>
        <p class="how-intro">A clear path to useful support for your crops.</p>
        <div class="how-grid">
            <div class="how-card">
                <div class="how-number">01</div>
                <strong>Tell us what you see</strong>
                <span>Ask about a crop concern or upload a clear leaf photo.</span>
            </div>
            <div class="how-card">
                <div class="how-number">02</div>
                <strong>Get focused guidance</strong>
                <span>Our advisory tools analyze your question or image.</span>
            </div>
            <div class="how-card">
                <div class="how-number">03</div>
                <strong>Plan your next step</strong>
                <span>Review practical information to support your field decisions.</span>
            </div>
        </div>
    </section>
    """,
    unsafe_allow_html=True
)


# ============================================================
# FOOTER
# ============================================================

st.markdown('<div id="about"></div>', unsafe_allow_html=True)
st.markdown("---")

footer_left, footer_right = st.columns([3, 1])
with footer_left:
    st.caption(
        "🌾 AI Farmer Advisory · Built to support, not replace, local agricultural expertise."
    )
with footer_right:
    st.caption("Field-ready guidance")
