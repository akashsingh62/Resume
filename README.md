# 🤖 ResumeIQ — AI Resume Analyzer

> An AI-powered resume screening system built with Streamlit + Google Gemini. Upload multiple resumes, paste a job description, and instantly get ranked candidates with skill analysis and detailed AI insights.

---

## 📸 Features

- 📄 **Multi-resume upload** — Upload multiple PDF resumes at once
- 💼 **Job description matching** — Paste any JD and match it against all resumes
- 🏆 **Smart ranking** — Resumes ranked by match score (TF-IDF / cosine similarity)
- 🔎 **Skill analysis** — See matched and missing skills per resume
- 🤖 **AI insights** — Gemini-powered analysis with strengths, gaps, and hiring recommendation
- 📱 **Responsive design** — Works on desktop and mobile

---

## 🗂️ Project Structure

```
resumeiq/
│
├── app.py               # Main Streamlit app (UI + logic)
├── resume_parser.py     # PDF text extraction & cleaning
├── matcher.py           # Resume ranking logic (TF-IDF / skill matching)
├── .env                 # API keys (never commit this)
├── requirements.txt     # Python dependencies
└── README.md
```

---

## ⚙️ Setup & Installation

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/resumeiq.git
cd resumeiq
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Add your Gemini API key

Create a `.env` file in the root directory:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

> Get your free API key at [Google AI Studio](https://aistudio.google.com/app/apikey)

### 5. Run the app

```bash
streamlit run app.py
```

Open your browser at `http://localhost:8501`

---

## 📦 Requirements

```txt
streamlit
google-generativeai
python-dotenv
pdfplumber        # or pypdf2 — for PDF parsing
scikit-learn      # for TF-IDF ranking
```

Install all at once:

```bash
pip install streamlit google-generativeai python-dotenv pdfplumber scikit-learn
```

---

## 🚀 How to Use

1. **Upload resumes** — Click the upload area and select one or more `.pdf` files
2. **Paste job description** — Copy the full JD into the text box
3. **Click "Analyze Resumes"** — The app will:
   - Parse and clean all resume text
   - Score and rank each resume against the JD
   - Show matched and missing skills
   - Generate AI-powered insights via Gemini
4. **Review results** — Expand any resume card to see full skill breakdown and AI feedback

---

## 🧠 How It Works

```
PDF Upload  →  Text Extraction  →  Text Cleaning
                                        ↓
                              TF-IDF Vectorization
                                        ↓
                              Cosine Similarity Score
                                        ↓
                         Skill Matching (matched / missing)
                                        ↓
                        Gemini LLM → AI Resume Analysis
```

| Component | Description |
|---|---|
| `resume_parser.py` | Extracts raw text from PDFs, removes noise |
| `matcher.py` | Vectorizes JD + resumes, computes similarity scores, extracts skills |
| `app.py` | Streamlit UI, orchestrates the full pipeline |
| Gemini API | Generates human-readable recruiter-style feedback |

---

## 🔑 Environment Variables

| Variable | Description |
|---|---|
| `GEMINI_API_KEY` | Your Google Gemini API key |

---

## 📌 Notes

- Only **PDF** format is supported for resume uploads
- Gemini analysis requires an active internet connection
- API usage is subject to [Google Gemini's rate limits](https://ai.google.dev/pricing)
- Never commit your `.env` file — add it to `.gitignore`

---

## 🛡️ .gitignore Recommendation

```gitignore
.env
__pycache__/
*.pyc
venv/
.streamlit/
```

---

## 🙌 Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you'd like to change.

---

## 📄 License

[MIT](https://choosealicense.com/licenses/mit/)

---

<p align="center">Built with ❤️ using Streamlit & Google Gemini</p>