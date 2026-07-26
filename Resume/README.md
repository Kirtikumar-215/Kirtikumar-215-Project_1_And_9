# 📄 Smart Resume Parser (Python + Streamlit + spaCy NLP)

An offline, high-performance resume parsing application built using **Python**, **Streamlit**, **PyMuPDF**, **python-docx**, **spaCy**, and **Regex**. It extracts structured information (Name, Email, Phone, Skills, Education, Work Experience) from uploaded PDF, DOCX, and TXT resumes and provides interactive editing, Job Description skill matching, and CSV/JSON export.

---

## 🌟 Key Features

1. **Multi-Format Raw Text Extraction**:
   - PDF support via **PyMuPDF (`fitz`)**.
   - DOCX support via **python-docx**.
   - Plain text (.txt) support.
2. **NLP Entity Extraction & Pattern Parsing**:
   - **Candidate Name**: Hybrid extraction using spaCy (`en_core_web_sm`) `PERSON` NER and top-of-resume positional heuristics.
   - **Email & Phone**: Validated international regular expressions.
   - **Skills Extraction**: 60+ core technical and soft skills matched using boundary-aware regex matching.
   - **Education History**: Degree identification (B.S., B.Tech, M.S., Ph.D.), institution matching (`ORG` entities / keywords), and graduation years.
   - **Work Experience**: Job titles, organization names, and employment date durations (`Jan 2021 - Present`).
3. **Interactive Streamlit UI**:
   - **Single Resume Analysis**: Dashboard cards + live editable fields (`st.data_editor`) to manually correct any field before export.
   - **Batch Resume Analysis**: Upload multiple resumes simultaneously for a unified candidate summary table.
   - **Job Description Skill Matcher**: Paste a job description to calculate skill overlap percentage, matched skills, and missing skills.
   - **Raw Text & Highlight Viewer**: Inspect full extracted document text for verification.
   - **One-Click Export**: Download structured data in clean **CSV** and **JSON** formats.

---

## 📁 Project Structure

```text
├── app.py                # Streamlit Web Application UI & state management
├── extractor.py          # Functions to extract text from PDF, DOCX, and TXT
├── parser.py             # NLP (spaCy) and Regex parsing engine + skill matcher
├── generate_samples.py   # Utility script to generate sample test resumes
├── requirements.txt      # Project dependencies
└── README.md             # Setup guide, architectural walkthrough & interview guide
```

---

## 🚀 Quickstart & Installation

### 1. Clone or Open Workspace
Navigate to the project directory:
```bash
cd d:\Downloads\Resume
```

### 2. Install Dependencies
Install all required Python packages:
```bash
pip install -r requirements.txt
```

### 3. Download spaCy English Model
Install the small English NLP model for spaCy:
```bash
python -m spacy download en_core_web_sm
```

### 4. Generate Sample Test Resumes
Run the sample generator to create test files (`sample_resumes/` folder):
```bash
python generate_samples.py
```

### 5. Launch the Streamlit App
Start the web interface:
```bash
streamlit run app.py
```
Open your browser at `http://localhost:8501`.

---

## 🧠 Interview Guide & Technical Deep-Dive

When presenting this project in an internship interview, follow this breakdown:

### 1. High-Level Architecture
> *"The Smart Resume Parser follows a modular pipe-and-filter architecture: File Extraction → Text Preprocessing → Information Extraction Engine (NER + Regex) → Interactive UI / Editing → Export & JD Matching."*

### 2. Why PyMuPDF over PyPDF2 or PDFMiner?
- **PyMuPDF (`fitz`)** is C-backed (MuPDF engine), making it up to **10x faster** than pure-Python PDF parsers. It accurately extracts vector text spans and line breaks while running completely offline.

### 3. How Does Candidate Name Extraction Work?
- **Challenge**: Resumes have diverse layouts; names appear at the top but lack explicit section labels.
- **Solution**: A two-tier hybrid heuristic:
  1. Inspect the top 6 lines of text with spaCy's `PERSON` NER tagger.
  2. Apply layout filtering to exclude noise words (e.g. "Resume", "Curriculum Vitae", "Email") and ensure word count is valid (2-4 alphabetic tokens).

### 4. How Does Skill & Section Matching Avoid False Positives?
- Using strict Regex **word boundaries** (`\b`). For example, matching `C` or `R` without boundaries would falsely match the letter 'C' in "Certification". We use `(?:\b|(?<=\W))Skill(?:\b|(?=\W))` with `re.escape()` for skills like `C++` or `Vue.js`.

---

## 📈 Future Extensions for a Stronger Internship Portfolio

To make this project stand out even further:
1. **Transformer / LayoutLM Classification**: Use pre-trained spatial Transformer models like **LayoutLMv3** to classify text regions visually rather than relying solely on text stream headers.
2. **Fine-Tuned BERT for Custom NER**: Fine-tune a `bert-base-uncased` model on the Kaggle Resume Dataset to create custom entity tags (`JOB_TITLE`, `DEGREE`, `COLLEGE_NAME`, `SKILL`).
3. **Local LLM Zero-Shot Extraction**: Integrate local LLMs via **Ollama / Llama 3** to perform zero-shot JSON extraction for unstructured resumes.
