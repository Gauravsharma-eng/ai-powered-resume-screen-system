import os
import re
import json

import streamlit as st
import pandas as pd
from PIL import Image
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

try:
    from pypdf import PdfReader
except ImportError:  # fall back to the older package
    from PyPDF2 import PdfReader

# ---------------- ⚙️ CONSTANTS ----------------
MAX_RESUMES = 10
MAX_FILE_MB = 5
SIM_CAP = 0.5          # text similarity of 0.5 or more is treated as a full score (tunable)
W_SIM, W_SKILL = 0.6, 0.4
ICON_PATH = "assets/resumerank_icon.png"
BANNER_PATH = "assets/resumerank_banner.png"
GITHUB_URL = "https://github.com/Gauravsharma-eng"
LINKEDIN_URL = "https://linkedin.com/in/gaurav-sharma-aa584a257"

SKILLS = [
    "python", "sql", "mysql", "java", "javascript", "c++", "machine learning", "deep learning",
    "nlp", "computer vision", "tensorflow", "pytorch", "scikit-learn", "pandas", "numpy",
    "data analysis", "data visualization", "power bi", "tableau", "excel", "statistics",
    "streamlit", "flask", "django", "fastapi", "rest api", "docker", "git", "aws", "azure",
    "linux", "langchain", "llm", "rag", "opencv", "communication", "leadership", "teamwork",
    "problem solving",
]
SKILL_PATTERNS = {
    s: re.compile(r"(?<![a-z0-9+#])" + re.escape(s) + r"(?:s)?(?![a-z0-9+#])") for s in SKILLS
}

SAMPLE_JD = (
    "We are hiring a Machine Learning Engineer with strong Python and SQL skills. "
    "Experience with machine learning, deep learning, NLP, PyTorch or TensorFlow and data analysis "
    "is required. Knowledge of Streamlit or Flask for deployment, Git, and good communication "
    "skills are a plus."
)
SAMPLE_RESUMES = [
    (
        "Aarav_Mehta_ML_Engineer",
        "Aarav Mehta - Machine Learning Engineer. Python, SQL, machine learning, deep learning, NLP, "
        "PyTorch, TensorFlow, pandas, numpy. Built an NLP text classification system and a RAG chatbot "
        "deployed with Streamlit and Flask. Strong data analysis, Git, communication and teamwork. "
        "B.Tech in Computer Science.",
    ),
    (
        "Neha_Verma_Data_Analyst",
        "Neha Verma - Data Analyst. Excel, SQL, Power BI, Tableau, data analysis, statistics, Python "
        "basics with pandas. Built sales dashboards and automated weekly reports. Good communication "
        "and problem solving.",
    ),
    (
        "Rohan_Gupta_Marketing",
        "Rohan Gupta - Digital Marketing Executive. Social media campaigns, SEO, content writing, brand "
        "management, email marketing. Leadership and communication skills. Managed a team of five "
        "interns.",
    ),
]

# ---------------- ⚙️ PAGE CONFIG ----------------
try:
    page_icon = Image.open(ICON_PATH)
except Exception:
    page_icon = "🎯"

st.set_page_config(page_title="ResumeRank | AI Resume Ranking System", layout="wide", page_icon=page_icon)

st.markdown(
    """
    <style>
    .stApp { background-color:#12151c; color:white; }
    h1 { text-align:center; color:#4CAF50; font-weight:800; }
    .subtitle { text-align:center; color:#9aa4b2; margin-top:-10px; }
    .best-card { padding:18px; background:linear-gradient(90deg,#2e7d32,#4CAF50);
                 border-radius:12px; text-align:center; color:white; font-size:22px; margin:12px 0; }
    .privacy { color:#7a8294; font-size:13px; text-align:center; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------- 🔐 FIREBASE (OPTIONAL LOGIN) ----------------
firebaseConfig = {
    "apiKey": "AIzaSyBGpk8kNpoXi1WD0tFBrglzJ8hNZjyVCVY",
    "authDomain": "resume-ranking-system-42b7e.firebaseapp.com",
    "projectId": "resume-ranking-system-42b7e",
    "storageBucket": "resume-ranking-system-42b7e.firebasestorage.app",
    "messagingSenderId": "921266630636",
    "appId": "1:921266630636:web:cab54110158f28be025ac9",
    "databaseURL": "",
}

auth = None
try:
    import pyrebase

    auth = pyrebase.initialize_app(firebaseConfig).auth()
except Exception:
    auth = None  # guest mode still works if Firebase is unavailable


def firebase_error(e: Exception) -> str:
    try:
        code = json.loads(e.args[1])["error"]["message"]
    except Exception:
        return "Something went wrong. Please try again."
    friendly = {
        "EMAIL_EXISTS": "This email is already registered. Try logging in.",
        "WEAK_PASSWORD": "Password must be at least 6 characters.",
        "INVALID_EMAIL": "Please enter a valid email address.",
        "INVALID_LOGIN_CREDENTIALS": "Invalid email or password.",
        "EMAIL_NOT_FOUND": "No account found with this email.",
        "INVALID_PASSWORD": "Invalid email or password.",
    }
    for key, msg in friendly.items():
        if code.startswith(key):
            return msg
    return "Something went wrong. Please try again."


# ---------------- 🧠 SESSION STATE ----------------
defaults = {"logged_in": False, "user_email": "", "use_sample": False, "jd": ""}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ---------------- 🚪 ENTRY SCREEN ----------------
if not st.session_state.logged_in:
    if os.path.exists(BANNER_PATH):
        _, banner_col, _ = st.columns([1, 2, 1])
        banner_col.image(BANNER_PATH, use_container_width=True)
    else:
        st.title("🎯 AI Resume Ranking System")
    st.markdown(
        '<p class="subtitle">Rank resumes against a job description using NLP and spot missing skills in seconds.</p>',
        unsafe_allow_html=True,
    )
    st.write("")
    _, mid, _ = st.columns([1, 2, 1])
    with mid:
        if st.button("🚀 Continue as Guest (no sign-up needed)", type="primary", use_container_width=True):
            st.session_state.logged_in = True
            st.session_state.user_email = "Guest"
            st.rerun()

        if auth is not None:
            with st.expander("🔐 Login or sign up (optional)"):
                choice = st.radio("Option", ["Login", "Sign Up"], horizontal=True, label_visibility="collapsed")
                email = st.text_input("Email")
                password = st.text_input("Password", type="password")
                if choice == "Sign Up":
                    if st.button("Create Account"):
                        try:
                            auth.create_user_with_email_and_password(email, password)
                            st.success("✅ Account created. You can log in now.")
                        except Exception as e:
                            st.error(f"❌ {firebase_error(e)}")
                else:
                    if st.button("Login"):
                        try:
                            auth.sign_in_with_email_and_password(email, password)
                            st.session_state.logged_in = True
                            st.session_state.user_email = email
                            st.rerun()
                        except Exception as e:
                            st.error(f"❌ {firebase_error(e)}")
    st.stop()


# ---------------- 🧮 FUNCTIONS ----------------
def extract_text_from_pdf(file) -> str:
    pdf = PdfReader(file)
    return "".join((page.extract_text() or "") for page in pdf.pages).strip()


def find_skills(text: str) -> list:
    text = text.lower()
    return [s for s, pat in SKILL_PATTERNS.items() if pat.search(text)]


def text_similarity(job_description: str, resumes: list) -> list:
    vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    matrix = vec.fit_transform([job_description] + resumes)
    return cosine_similarity(matrix[0:1], matrix[1:]).flatten()


def verdict(score: float) -> str:
    if score >= 75:
        return "🔥 Strong match"
    if score >= 50:
        return "✅ Good fit. Add the missing skills"
    return "⚡ Needs improvement"


def analyze(job_description: str, items: list) -> pd.DataFrame:
    texts = [t for _, t in items]
    sims = text_similarity(job_description, texts)
    required = find_skills(job_description)

    rows = []
    for (name, text), sim in zip(items, sims):
        have = set(find_skills(text))
        matched = [s for s in required if s in have]
        missing = [s for s in required if s not in have]
        sim_scaled = min(sim / SIM_CAP, 1.0) * 100
        coverage = (len(matched) / len(required) * 100) if required else None
        overall = W_SIM * sim_scaled + W_SKILL * coverage if required else sim_scaled
        rows.append(
            {
                "Resume": name,
                "Overall Score": round(overall, 1),
                "Text Similarity (%)": round(sim * 100, 1),
                "Skill Coverage (%)": round(coverage, 1) if coverage is not None else None,
                "Matched Skills": ", ".join(matched) or "-",
                "Missing Skills": ", ".join(missing) or "None 🎉",
                "Verdict": verdict(overall),
            }
        )

    df = pd.DataFrame(rows).sort_values("Overall Score", ascending=False).reset_index(drop=True)
    medals = ["🥇", "🥈", "🥉"]
    df.insert(0, "Rank", [f"{medals[i]} {i + 1}" if i < 3 else f"{i + 1}" for i in range(len(df))])
    if not required:
        df = df.drop(columns=["Skill Coverage (%)"])
    return df


def collect_resumes(files):
    items, skipped = [], []
    for f in files[:MAX_RESUMES]:
        if f.size > MAX_FILE_MB * 1024 * 1024:
            skipped.append(f"{f.name} (over {MAX_FILE_MB} MB)")
            continue
        try:
            text = extract_text_from_pdf(f)
        except Exception:
            skipped.append(f"{f.name} (could not be read)")
            continue
        if len(text) < 30:
            skipped.append(f"{f.name} (no readable text, maybe a scanned PDF)")
            continue
        items.append((f.name, text))
    if len(files) > MAX_RESUMES:
        skipped.append(f"{len(files) - MAX_RESUMES} file(s) beyond the {MAX_RESUMES}-resume limit")
    return items, skipped


def load_sample():
    st.session_state.jd = SAMPLE_JD
    st.session_state.use_sample = True


def clear_sample():
    st.session_state.jd = ""
    st.session_state.use_sample = False


def log_out():
    st.session_state.logged_in = False
    st.session_state.user_email = ""
    clear_sample()


# ---------------- 📎 SIDEBAR ----------------
with st.sidebar:
    if os.path.exists(ICON_PATH):
        st.image(ICON_PATH, width=70)
    st.title("ResumeRank")
    st.info(f"Signed in as **{st.session_state.user_email}**")
    st.markdown("**How it works**")
    st.caption("PDF text → TF-IDF vectors → cosine similarity with the job description → skill gap check → ranked list")
    st.markdown("**Tech**")
    st.caption("Streamlit • Scikit-learn (TF-IDF) • Pandas • Firebase Auth • Python")
    st.markdown(f"Built by **Gaurav Sharma**  \n[🔗 GitHub]({GITHUB_URL}) | [💼 LinkedIn]({LINKEDIN_URL})")
    st.button("🚪 Exit" if st.session_state.user_email == "Guest" else "🚪 Logout", on_click=log_out)

# ---------------- 🚀 MAIN UI ----------------
st.title("🎯 AI Resume Ranking System")
st.markdown(
    '<p class="subtitle">Upload resumes, paste a job description, and get a ranked shortlist with skill gaps.</p>',
    unsafe_allow_html=True,
)

b1, b2, _ = st.columns([1.2, 1, 2.8])
b1.button("✨ Load sample demo", on_click=load_sample, use_container_width=True)
b2.button("🧹 Clear", on_click=clear_sample, use_container_width=True)
st.markdown("---")

col1, col2 = st.columns(2)
with col1:
    st.subheader("📤 Upload Resumes")
    uploaded_files = st.file_uploader(
        f"Upload PDF resumes (up to {MAX_RESUMES}, {MAX_FILE_MB} MB each)",
        type=["pdf"],
        accept_multiple_files=True,
    )
    if st.session_state.use_sample and not uploaded_files:
        st.info("Using 3 built-in sample resumes. Upload your own PDFs to replace them.")
with col2:
    st.subheader("📝 Job Description")
    job_description = st.text_area("Paste the job description", height=220, key="jd")

if st.button("🚀 Analyze & Rank Resumes", type="primary", use_container_width=True):
    if uploaded_files:
        items, skipped = collect_resumes(uploaded_files)
    elif st.session_state.use_sample:
        items, skipped = SAMPLE_RESUMES, []
    else:
        items, skipped = [], []

    if not job_description.strip() or not (items or skipped):
        st.warning("⚠️ Add at least one resume (or load the sample demo) and a job description.")
    else:
        for msg in skipped:
            st.warning(f"Skipped: {msg}")
        if not items:
            st.error("No readable resumes to analyze.")
        else:
            with st.spinner("Analyzing resumes..."):
                try:
                    results = analyze(job_description, items)
                except ValueError:
                    st.error("The job description needs more meaningful words. Please add more detail.")
                    st.stop()

            st.header("📊 Ranking Results")
            m1, m2, m3 = st.columns(3)
            m1.metric("Resumes analyzed", len(results))
            m2.metric("Best score", f"{results.iloc[0]['Overall Score']:.1f}")
            m3.metric("Average score", f"{results['Overall Score'].mean():.1f}")

            st.markdown(
                f"<div class='best-card'>🏆 Best match: <b>{results.iloc[0]['Resume']}</b><br>"
                f"⭐ Overall score: {results.iloc[0]['Overall Score']:.1f} / 100</div>",
                unsafe_allow_html=True,
            )

            config = {
                "Overall Score": st.column_config.ProgressColumn(
                    "Overall Score", min_value=0, max_value=100, format="%.1f"
                ),
                "Text Similarity (%)": st.column_config.ProgressColumn(
                    "Text Similarity (%)", min_value=0, max_value=100, format="%.1f"
                ),
            }
            if "Skill Coverage (%)" in results.columns:
                config["Skill Coverage (%)"] = st.column_config.ProgressColumn(
                    "Skill Coverage (%)", min_value=0, max_value=100, format="%.1f"
                )
            else:
                st.info("No known skills were found in the job description, so ranking uses text similarity only.")

            st.dataframe(results, use_container_width=True, hide_index=True, column_config=config)

            st.subheader("📈 Overall Score by Resume")
            st.bar_chart(results.set_index("Resume")["Overall Score"], color="#4CAF50")

            st.download_button(
                "📥 Download Ranking Report (CSV)",
                data=results.to_csv(index=False).encode("utf-8"),
                file_name="resume_ranking_report.csv",
                mime="text/csv",
            )
            st.toast("Ranking completed", icon="✅")

with st.expander("ℹ️ How scoring works"):
    st.markdown(
        f"""
- **Text Similarity:** TF-IDF (1-2 word phrases, stop words removed) and cosine similarity between the resume and the job description.
- **Skill Coverage:** share of the skills found in the job description that also appear in the resume (from a built-in list of {len(SKILLS)} common skills).
- **Overall Score:** {int(W_SIM*100)}% text similarity (a similarity of {SIM_CAP} counts as a full score) + {int(W_SKILL*100)}% skill coverage.
- This is a keyword-based screening aid, **not** a replacement for human review.
"""
    )

st.markdown(
    '<p class="privacy">🔒 Resumes are processed in memory during your session and are not stored.</p>',
    unsafe_allow_html=True,
)
