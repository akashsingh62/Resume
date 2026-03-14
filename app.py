

from dotenv import load_dotenv
import streamlit as st
import google.generativeai as genai
from resume_parser import extract_text_from_pdf, clean_text
from matcher import rank_resumes
import os

# ----------------------------------
# PAGE CONFIG
# ----------------------------------
st.set_page_config(
    page_title="ResumeIQ - AI Resume Analyzer",
    page_icon="🤖",
    layout="wide"
)

# ----------------------------------
# GEMINI API CONFIG
load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-3-flash-preview")


# ----------------------------------
# CUSTOM CSS
# ----------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;400;500;600;700&display=swap');

/* ---- GLOBAL RESET & BASE ---- */
*, *::before, *::after { box-sizing: border-box; }

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    color: #e2e8f0;
}

.stApp {
    background: #050a14;
    background-image:
        radial-gradient(ellipse 80% 50% at 50% -10%, rgba(56, 189, 248, 0.12), transparent),
        radial-gradient(ellipse 60% 40% at 80% 80%, rgba(99, 102, 241, 0.08), transparent);
}

/* ---- BLOCK CONTAINER ---- */
.block-container {
    padding: 2rem 2rem 4rem 2rem !important;
    max-width: 1200px !important;
    margin: 0 auto;
}

/* ---- HERO ---- */
.hero-wrap {
    text-align: center;
    padding: 3rem 1rem 2rem;
    position: relative;
}

.hero-badge {
    display: inline-block;
    background: rgba(56, 189, 248, 0.1);
    border: 1px solid rgba(56, 189, 248, 0.3);
    color: #38bdf8;
    font-family: 'Space Mono', monospace;
    font-size: 11px;
    letter-spacing: 2px;
    text-transform: uppercase;
    padding: 5px 16px;
    border-radius: 999px;
    margin-bottom: 18px;
}

.hero-title {
    font-family: 'Space Mono', monospace;
    font-size: clamp(32px, 6vw, 58px);
    font-weight: 700;
    letter-spacing: -1px;
    line-height: 1.1;
    margin: 0 0 14px;
    background: linear-gradient(135deg, #f1f5f9 30%, #38bdf8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}

.hero-sub {
    color: #64748b;
    font-size: clamp(14px, 2vw, 16px);
    font-weight: 400;
    margin: 0;
    max-width: 480px;
    margin-inline: auto;
    line-height: 1.6;
}

/* ---- DIVIDER ---- */
.custom-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(56,189,248,0.25), transparent);
    border: none;
    margin: 2rem 0;
}

/* ---- CARDS ---- */
.glass-card {
    background: rgba(15, 23, 42, 0.85);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 16px;
    padding: 24px;
    margin-bottom: 1.5rem;
    box-shadow: 0 4px 32px rgba(0,0,0,0.3);
    transition: border-color 0.2s;
}

.glass-card:hover {
    border-color: rgba(56,189,248,0.2);
}

.card-label {
    font-family: 'Space Mono', monospace;
    font-size: 11px;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: #38bdf8;
    margin-bottom: 12px;
    display: block;
}

/* ---- RANK CARDS ---- */
.rank-card {
    background: rgba(15, 23, 42, 0.9);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 14px;
    padding: 18px 20px;
    margin-bottom: 12px;
    display: flex;
    align-items: center;
    gap: 18px;
    transition: all 0.2s ease;
    position: relative;
    overflow: hidden;
}

.rank-card::before {
    content: '';
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 3px;
    background: linear-gradient(180deg, #38bdf8, #6366f1);
    border-radius: 3px 0 0 3px;
}

.rank-card.gold::before  { background: linear-gradient(180deg, #f59e0b, #fbbf24); }
.rank-card.silver::before { background: linear-gradient(180deg, #94a3b8, #cbd5e1); }
.rank-card.bronze::before { background: linear-gradient(180deg, #b45309, #d97706); }

.rank-number {
    font-family: 'Space Mono', monospace;
    font-size: 28px;
    font-weight: 700;
    color: rgba(255,255,255,0.1);
    min-width: 44px;
    line-height: 1;
}

.rank-info { flex: 1; min-width: 0; }

.rank-filename {
    font-weight: 600;
    font-size: 15px;
    color: #f1f5f9;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    margin-bottom: 2px;
}

.rank-score-label {
    font-size: 12px;
    color: #64748b;
    font-family: 'Space Mono', monospace;
}

.rank-score-pill {
    font-family: 'Space Mono', monospace;
    font-size: 18px;
    font-weight: 700;
    padding: 6px 14px;
    border-radius: 10px;
    background: rgba(56,189,248,0.12);
    color: #38bdf8;
    white-space: nowrap;
}

.rank-score-pill.gold   { background: rgba(245,158,11,0.15); color: #fbbf24; }
.rank-score-pill.silver { background: rgba(148,163,184,0.12); color: #cbd5e1; }
.rank-score-pill.bronze { background: rgba(180,83,9,0.15); color: #d97706; }

/* ---- SKILL TAGS ---- */
.skill-wrap { display: flex; flex-wrap: wrap; gap: 6px; }

.skill-tag {
    font-size: 12px;
    font-family: 'DM Sans', sans-serif;
    font-weight: 500;
    padding: 5px 12px;
    border-radius: 8px;
    display: inline-block;
}

.skill-good {
    background: rgba(6, 78, 59, 0.5);
    border: 1px solid rgba(16,185,129,0.3);
    color: #6ee7b7;
}

.skill-bad {
    background: rgba(127, 29, 29, 0.5);
    border: 1px solid rgba(239,68,68,0.3);
    color: #fca5a5;
}

.skill-section-title {
    font-size: 12px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 10px;
    color: #94a3b8;
}

/* ---- METRIC CARDS ---- */
.metric-row {
    display: flex;
    gap: 16px;
    margin-bottom: 1.5rem;
    flex-wrap: wrap;
}

.metric-box {
    flex: 1;
    min-width: 120px;
    background: rgba(15,23,42,0.9);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 14px;
    padding: 20px 18px;
    text-align: center;
}

.metric-value {
    font-family: 'Space Mono', monospace;
    font-size: 30px;
    font-weight: 700;
    color: #38bdf8;
    line-height: 1;
    margin-bottom: 6px;
}

.metric-label {
    font-size: 12px;
    color: #64748b;
    text-transform: uppercase;
    letter-spacing: 1px;
    font-weight: 500;
}

/* ---- SECTION HEADER ---- */
.section-header {
    font-family: 'Space Mono', monospace;
    font-size: 13px;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: #38bdf8;
    margin-bottom: 16px;
    padding-bottom: 10px;
    border-bottom: 1px solid rgba(56,189,248,0.15);
}

/* ---- STREAMLIT OVERRIDES ---- */
.stTextArea textarea {
    background: rgba(15, 23, 42, 0.9) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 14px !important;
    resize: none !important;
    transition: border-color 0.2s !important;
}

.stTextArea textarea:focus {
    border-color: rgba(56,189,248,0.4) !important;
    box-shadow: 0 0 0 2px rgba(56,189,248,0.1) !important;
    outline: none !important;
}

.stFileUploader {
    background: rgba(15, 23, 42, 0.5) !important;
    border: 1px dashed rgba(56,189,248,0.25) !important;
    border-radius: 12px !important;
    transition: border-color 0.2s !important;
}

.stFileUploader:hover {
    border-color: rgba(56,189,248,0.5) !important;
}

/* Analyze button */
.stButton > button {
    background: linear-gradient(135deg, #0ea5e9, #6366f1) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 14px 28px !important;
    font-family: 'Space Mono', monospace !important;
    font-size: 13px !important;
    letter-spacing: 1px !important;
    font-weight: 700 !important;
    width: 100% !important;
    cursor: pointer !important;
    transition: opacity 0.2s, transform 0.1s !important;
    box-shadow: 0 4px 20px rgba(14,165,233,0.25) !important;
}

.stButton > button:hover {
    opacity: 0.9 !important;
    transform: translateY(-1px) !important;
}

.stButton > button:active {
    transform: translateY(0px) !important;
}

/* Progress bar */
.stProgress > div > div > div > div {
    background: linear-gradient(90deg, #38bdf8, #6366f1) !important;
    border-radius: 999px !important;
}

.stProgress > div > div {
    background: rgba(255,255,255,0.06) !important;
    border-radius: 999px !important;
    height: 6px !important;
}

/* Expander */
.streamlit-expanderHeader {
    background: rgba(15,23,42,0.8) !important;
    border: 1px solid rgba(255,255,255,0.07) !important;
    border-radius: 10px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 14px !important;
    font-weight: 600 !important;
    color: #e2e8f0 !important;
}

.streamlit-expanderContent {
    background: rgba(15,23,42,0.6) !important;
    border: 1px solid rgba(255,255,255,0.05) !important;
    border-top: none !important;
    border-radius: 0 0 10px 10px !important;
    padding: 16px !important;
}

/* Divider */
hr {
    border-color: rgba(255,255,255,0.06) !important;
    margin: 2rem 0 !important;
}

/* Spinner */
.stSpinner > div { border-top-color: #38bdf8 !important; }

/* Warning */
.stAlert {
    background: rgba(245,158,11,0.1) !important;
    border: 1px solid rgba(245,158,11,0.3) !important;
    border-radius: 10px !important;
    color: #fcd34d !important;
}

/* Subheader override */
h2, h3 {
    font-family: 'Space Mono', monospace !important;
    font-size: 14px !important;
    letter-spacing: 1.5px !important;
    text-transform: uppercase !important;
    color: #38bdf8 !important;
    font-weight: 700 !important;
    margin-bottom: 16px !important;
    padding-bottom: 10px !important;
    border-bottom: 1px solid rgba(56,189,248,0.15) !important;
}

/* Label override */
label, .stTextArea label, .stFileUploader label {
    font-family: 'DM Sans', sans-serif !important;
    font-size: 13px !important;
    color: #94a3b8 !important;
    font-weight: 500 !important;
}

/* Responsive tweaks */
@media (max-width: 768px) {
    .block-container { padding: 1rem 1rem 3rem !important; }
    .hero-wrap { padding: 2rem 0.5rem 1.5rem; }
    .rank-card { flex-wrap: wrap; }
    .rank-score-pill { font-size: 15px; }
    .metric-row { flex-direction: column; }
    .metric-box { padding: 14px 12px; }
}

@media (max-width: 480px) {
    .rank-number { font-size: 20px; min-width: 32px; }
    .rank-filename { font-size: 13px; }
    .glass-card { padding: 16px; }
}
</style>
""", unsafe_allow_html=True)


# ----------------------------------
# HERO SECTION
# ----------------------------------
st.markdown("""
<div class="hero-wrap">
    <div class="hero-badge">✦ AI-Powered Screening</div>
    <h1 class="hero-title">ResumeIQ</h1>
    <p class="hero-sub">Upload resumes, paste a job description, and let AI rank & analyze every candidate instantly.</p>
</div>
""", unsafe_allow_html=True)

st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)


# ----------------------------------
# LLM ANALYSIS FUNCTION
# ----------------------------------
def analyze_resume_with_llm(resume_text, job_description):
    prompt = f"""
You are an expert AI recruiter.

Analyze the following resume based on the job description.

Resume:
{resume_text}

Job Description:
{job_description}

Provide:
1. Resume summary
2. Key strengths
3. Missing skills
4. Resume improvement suggestions
5. Hiring recommendation

Give the answer in clear bullet points.
"""
    response = model.generate_content(prompt)
    return response.text


# ----------------------------------
# INPUT SECTION
# ----------------------------------
col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("📄 Upload Resumes")
    uploaded_files = st.file_uploader(
        "Drop PDF resumes here or click to browse",
        type=["pdf"],
        accept_multiple_files=True,
        label_visibility="visible"
    )
    if uploaded_files:
        st.markdown(
            f'<p style="color:#6ee7b7; font-size:13px; margin-top:8px; font-family:\'Space Mono\',monospace;">✓ {len(uploaded_files)} file(s) loaded</p>',
            unsafe_allow_html=True
        )
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("💼 Job Description")
    job_description = st.text_area(
        "Paste the full job description",
        height=200,
        placeholder="e.g. We are looking for a Python developer with 3+ years experience in ML, FastAPI, and cloud platforms...",
        label_visibility="visible"
    )
    st.markdown('</div>', unsafe_allow_html=True)

analyze_button = st.button("🚀 Analyze Resumes", use_container_width=True)


# ----------------------------------
# MAIN PROCESS
# ----------------------------------
if analyze_button:

    if not uploaded_files or not job_description:
        st.warning("⚠  Please upload at least one resume and provide a job description.")
        st.stop()

    resumes_dict = {}

    with st.spinner("Parsing resumes..."):
        for file in uploaded_files:
            raw_text = extract_text_from_pdf(file)
            clean_resume = clean_text(raw_text)
            resumes_dict[file.name] = clean_resume

    clean_job = clean_text(job_description)
    results = rank_resumes(resumes_dict, clean_job)

    st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)

    # ----------------------------------
    # METRICS
    # ----------------------------------
    st.markdown(f"""
    <div class="metric-row">
        <div class="metric-box">
            <div class="metric-value">{len(results)}</div>
            <div class="metric-label">Resumes Scanned</div>
        </div>
        <div class="metric-box">
            <div class="metric-value">{results[0]['score']}%</div>
            <div class="metric-label">Best Match</div>
        </div>
        <div class="metric-box">
            <div class="metric-value">AI</div>
            <div class="metric-label">Gemini Model</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ----------------------------------
    # RANKINGS
    # ----------------------------------
    st.subheader("🏆 Resume Rankings")

    medal_classes = ["gold", "silver", "bronze"]

    for i, r in enumerate(results):
        rank_class = medal_classes[i] if i < 3 else ""
        score_class = medal_classes[i] if i < 3 else ""
        medal = ["🥇", "🥈", "🥉"][i] if i < 3 else f"#{i+1}"

        st.markdown(f"""
        <div class="rank-card {rank_class}">
            <div class="rank-number">0{i+1}</div>
            <div class="rank-info">
                <div class="rank-filename">{medal} &nbsp;{r['filename']}</div>
                <div class="rank-score-label">match score</div>
            </div>
            <div class="rank-score-pill {score_class}">{r['score']}%</div>
        </div>
        """, unsafe_allow_html=True)

        st.progress(r["score"] / 100)

    st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)

    # ----------------------------------
    # SKILL ANALYSIS
    # ----------------------------------
    st.subheader("🔎 Skill Analysis")

    for r in results:
        with st.expander(f"  {r['filename']}  —  {r['score']}% match"):
            colA, colB = st.columns(2, gap="medium")

            with colA:
                st.markdown('<div class="skill-section-title">✅ Matched Skills</div>', unsafe_allow_html=True)
                if r["matched_skills"]:
                    tags = "".join(
                        f'<span class="skill-tag skill-good">{s}</span>'
                        for s in r["matched_skills"]
                    )
                    st.markdown(f'<div class="skill-wrap">{tags}</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<p style="color:#64748b; font-size:13px;">No matched skills found.</p>', unsafe_allow_html=True)

            with colB:
                st.markdown('<div class="skill-section-title">❌ Missing Skills</div>', unsafe_allow_html=True)
                if r["missing_skills"]:
                    tags = "".join(
                        f'<span class="skill-tag skill-bad">{s}</span>'
                        for s in r["missing_skills"]
                    )
                    st.markdown(f'<div class="skill-wrap">{tags}</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<p style="color:#64748b; font-size:13px;">No missing skills — great fit!</p>', unsafe_allow_html=True)

    st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)

    # ----------------------------------
    # AI ANALYSIS
    # ----------------------------------
    st.subheader("🤖 AI Resume Insights")

    for r in results:
        with st.expander(f"  AI Analysis — {r['filename']}"):
            resume_text = resumes_dict[r["filename"]]
            with st.spinner("Analyzing with Gemini..."):
                feedback = analyze_resume_with_llm(resume_text, clean_job)
            st.markdown(feedback)