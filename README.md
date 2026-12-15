<p align="center">
  <img src="assets/resumerank_banner.png" alt="ResumeRank: AI Resume Screening & Ranking System" width="720">
</p>

<p align="center">
  <b>Rank resumes against a job description and see the skill gaps in seconds.</b>
</p>

<p align="center">
  <a href="https://smart-screening-system.streamlit.app/"><b>🚀 Live Demo</b></a> ·
  <a href="https://linkedin.com/in/gaurav-sharma-aa584a257">LinkedIn</a> ·
  <a href="https://github.com/Gauravsharma-eng">GitHub</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11-blue" alt="Python">
  <img src="https://img.shields.io/badge/Streamlit-App-red" alt="Streamlit">
  <img src="https://img.shields.io/badge/Scikit--learn-TF--IDF-orange" alt="Scikit-learn">
  <img src="https://img.shields.io/badge/NLP-Cosine%20Similarity-green" alt="NLP">
</p>

# 🎯 AI Resume Screening & Ranking System 📄📊

An NLP-powered tool that ranks resumes against a job description. Upload PDF resumes, paste a job description, and get a **ranked shortlist with match scores and missing skills**. Built with **Python, Scikit-learn (TF-IDF + cosine similarity) and Streamlit**.

## 🚀 Live Demo

👉 **https://smart-screening-system.streamlit.app/**

> ⏳ **If the app is sleeping:** click **"Yes, get this app back up!"** and wait about a minute. Free hosting puts apps to sleep after a period of inactivity.
>
> 🌐 **Best experience in Chrome or Edge.**

**Try it in 3 steps (no sign-up, no files needed)**

1. Click **"Continue as Guest"**.
2. Click **"Load sample demo"** to fill in a job description and 3 sample resumes.
3. Click **"Analyze & Rank Resumes"** and see the ranking.

<!-- Add screenshots or a demo GIF here, e.g.: ![Demo](assets/demo.gif) -->

## 🔹 Features

- **Guest mode:** Try the app instantly. Login and sign-up (Firebase Auth) are optional.
- **Sample demo:** One click loads a job description and sample resumes, so you can see results without uploading anything.
- **Bulk upload:** Upload up to 10 PDF resumes at once (5 MB each).
- **NLP ranking:** TF-IDF vectors (1-2 word phrases, stop words removed) and cosine similarity between each resume and the job description.
- **Skill gap detection:** Finds the skills asked for in the job description (from a list of 40 common skills) and shows which are **matched** and which are **missing** in each resume.
- **Overall score:** A combined score from text similarity and skill coverage, shown with progress bars.
- **Ranked results table** with medals, a summary of the best candidate, a bar chart and a verdict for each resume.
- **Downloadable report:** Export the ranking as a CSV file.
- **Friendly handling of problems:** Scanned PDFs, unreadable files, oversized files and very short job descriptions all give clear messages.
- **Privacy-friendly:** Resumes are processed in memory during the session and are not stored.
- **Dark themed UI** built with Streamlit.

## 🧠 How It Works

```
Resume PDFs → text extraction → TF-IDF vectors ─┐
                                                ├→ cosine similarity ─┐
Job description → TF-IDF vector ────────────────┘                     ├→ Overall score → Ranking
Job description → required skills → skill match with each resume ─────┘
```

| Score | What it measures |
|---|---|
| **Text Similarity** | How close the resume wording is to the job description (TF-IDF + cosine similarity) |
| **Skill Coverage** | Share of the skills in the job description that also appear in the resume |
| **Overall Score** | 60% text similarity + 40% skill coverage |

| Overall Score | Verdict |
|---|---|
| 75 and above | 🔥 Strong match |
| 50 to 74 | ✅ Good fit, add the missing skills |
| Below 50 | ⚡ Needs improvement |

> This is a keyword-based screening aid, **not** a replacement for human review.

## 🛠️ Technologies Used

| Technology | Role |
|---|---|
| Python 3.11 | Core language |
| Streamlit | Web interface and deployment |
| Scikit-learn | TF-IDF vectorizer and cosine similarity |
| Pandas | Results table and CSV report |
| pypdf | Text extraction from PDF resumes |
| Firebase Auth (pyrebase4) | Optional login and sign-up |

## 📁 File Structure

```
.
├── assets/
│   ├── resumerank_banner.png
│   └── resumerank_icon.png
├── app.py               # Main Streamlit application
├── requirements.txt     # Python dependencies
└── README.md            # Project documentation
```

## ⚡ How to Run Locally

1. **Clone the repository**
   ```bash
   git clone https://github.com/Gauravsharma-eng/ai-powered-resume-screen-system.git
   cd ai-powered-resume-screen-system
   ```

2. **Install dependencies** (Python 3.11 recommended)
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the app**
   ```bash
   streamlit run app.py
   ```

## ⚠️ Limitations

- Scoring is **keyword-based**. It does not understand context, seniority or the quality of experience.
- The skill list is built in (40 common skills), so skills outside the list are not detected.
- Scanned PDFs (images only) are not supported, because there is no text layer to read.
- Scores depend on the wording of the job description. A detailed description gives better results.
- Results are a screening aid and should always be reviewed by a person.

## 🔮 Future Improvements

- Support for DOCX and other file formats
- Skill extraction using Named Entity Recognition (NER) instead of a fixed list
- Semantic matching with sentence embeddings
- Highlighting the matching keywords inside each resume

## 👤 Author

**Gaurav Sharma**, AI/ML Engineer
Final Year B.Tech Student at VITM, Gwalior
[LinkedIn](https://linkedin.com/in/gaurav-sharma-aa584a257) · [GitHub](https://github.com/Gauravsharma-eng)

⭐ If you found this project useful, please give it a star!
