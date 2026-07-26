"""
app.py
------
Streamlit Web Application for Smart Resume Parser.
Provides single & batch resume uploading, interactive structured data editing,
live Job Description skill matching, raw text highlighting, and CSV/JSON exports.
"""

import json
import os
import pandas as pd
import streamlit as st

import extractor
import parser

# Streamlit Page Configuration
st.set_page_config(
    page_title="Smart Resume Parser",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling (Vanilla CSS for clean modern design)
st.markdown("""
<style>
    .main-title {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1E293B;
        margin-bottom: 0.2rem;
    }
    .sub-title {
        font-size: 1.05rem;
        color: #64748B;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 1rem;
        text-align: center;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        padding-left: 16px;
        padding-right: 16px;
        border-radius: 4px;
    }
    .skill-tag {
        display: inline-block;
        background-color: #E0F2FE;
        color: #0369A1;
        padding: 4px 10px;
        border-radius: 16px;
        font-size: 0.85rem;
        margin: 3px;
        font-weight: 500;
    }
</style>
""", unsafe_allow_html=True)


def main():
    # Sidebar Setup
    st.sidebar.title("📄 Smart Resume Parser")
    st.sidebar.markdown("---")
    
    app_mode = st.sidebar.radio(
        "Choose Mode:",
        ["Single Resume Analysis", "Batch Resumes Analysis", "About & Interview Guide"]
    )
    
    st.sidebar.markdown("---")
    
    # Model Diagnostics
    if parser.nlp is None:
        st.sidebar.warning("⚠️ spaCy 'en_core_web_sm' model not found!\nRun: `python -m spacy download en_core_web_sm`")
    else:
        st.sidebar.success("✅ spaCy NLP model active")
        
    st.sidebar.info("💡 **Offline Tool**: All text parsing and NLP extraction runs 100% locally on your machine.")

    # Main Header
    st.markdown('<div class="main-title">📄 Smart Resume Parser</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">Extract, edit, and export candidate information from PDF, DOCX, & TXT resumes.</div>', unsafe_allow_html=True)

    # ----------------------------------------------------
    # MODE 1: SINGLE RESUME ANALYSIS
    # ----------------------------------------------------
    if app_mode == "Single Resume Analysis":
        col_up, col_sample = st.columns([3, 1])

        with col_up:
            uploaded_file = st.file_uploader(
                "Upload a Resume (.pdf, .docx, .txt)",
                type=["pdf", "docx", "txt"],
                help="Select a candidate resume file to parse."
            )

        with col_sample:
            st.write("**Or try a sample:**")
            sample_dir = "sample_resumes"
            selected_sample = None
            if os.path.exists(sample_dir):
                sample_files = [f for f in os.listdir(sample_dir) if f.endswith(('.docx', '.txt'))]
                for sf in sample_files:
                    if st.button(f"📄 {sf}", key=f"btn_{sf}"):
                        selected_sample = os.path.join(sample_dir, sf)

        target_file = uploaded_file or selected_sample

        if target_file is not None:
            filename = target_file if isinstance(target_file, str) else target_file.name

            with st.spinner("Extracting text and running NLP entity recognition..."):
                raw_text, error_msg = extractor.extract_raw_text(target_file, filename)

            if error_msg:
                st.error(f"❌ Error: {error_msg}")
            else:
                parsed_data = parser.parse_resume(raw_text)

                st.success(f"Successfully processed `{os.path.basename(filename)}`")

                # Metrics Dashboard
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Candidate Name", parsed_data["Name"])
                m2.metric("Email Address", parsed_data["Email"])
                m3.metric("Skills Identified", len(parsed_data["Skills"]))
                m4.metric("Work Records", len(parsed_data["Work Experience"]))

                st.markdown("---")

                # Main Tabs
                tab1, tab2, tab3, tab4 = st.tabs([
                    "📝 Extracted Details & Editor",
                    "🎯 Job Description Skill Matcher",
                    "🔍 Text & Highlights",
                    "💾 Export Data"
                ])

                # TAB 1: EDITABLE FIELDS
                with tab1:
                    st.subheader("Candidate Information (Editable)")
                    st.caption("Review and correct any extracted field before exporting.")

                    col_left, col_right = st.columns(2)
                    with col_left:
                        edit_name = st.text_input("Candidate Name", value=parsed_data["Name"])
                        edit_email = st.text_input("Email Address", value=parsed_data["Email"])
                    with col_right:
                        edit_phone = st.text_input("Phone Number", value=parsed_data["Phone"])
                        skills_str = ", ".join(parsed_data["Skills"])
                        edit_skills_raw = st.text_area("Extracted Skills (comma-separated)", value=skills_str, height=100)

                    edit_skills = [s.strip() for s in edit_skills_raw.split(",") if s.strip()]

                    st.markdown("#### Education History")
                    edu_df = pd.DataFrame(parsed_data["Education"])
                    edited_edu_df = st.data_editor(edu_df, num_rows="dynamic", use_container_width=True)

                    st.markdown("#### Work Experience")
                    exp_df = pd.DataFrame(parsed_data["Work Experience"])
                    edited_exp_df = st.data_editor(exp_df, num_rows="dynamic", use_container_width=True)

                    # Update working dictionary
                    updated_data = {
                        "Name": edit_name,
                        "Email": edit_email,
                        "Phone": edit_phone,
                        "Skills": edit_skills,
                        "Education": edited_edu_df.to_dict(orient="records"),
                        "Work Experience": edited_exp_df.to_dict(orient="records")
                    }

                # TAB 2: JOB DESCRIPTION MATCHING
                with tab2:
                    st.subheader("🎯 Skill Matching against Job Description")
                    jd_input = st.text_area(
                        "Paste Target Job Description (JD) here:",
                        placeholder="e.g. We are looking for a Senior Software Engineer with strong experience in Python, Django, PostgreSQL, Docker, and AWS...",
                        height=180
                    )

                    if jd_input:
                        match_result = parser.match_job_description(updated_data["Skills"], jd_input)

                        score = match_result["match_score"]
                        st.markdown(f"### Skill Match Score: `{score}%`")
                        st.progress(min(1.0, score / 100.0))

                        c1, c2 = st.columns(2)
                        with c1:
                            st.markdown("##### ✅ Matched Skills")
                            if match_result["matched_skills"]:
                                for s in match_result["matched_skills"]:
                                    st.markdown(f"- **{s}**")
                            else:
                                st.write("None matched.")

                        with c2:
                            st.markdown("##### ⚠️ Missing / Required Skills")
                            if match_result["missing_skills"]:
                                for s in match_result["missing_skills"]:
                                    st.markdown(f"- {s}")
                            else:
                                st.write("No missing skills identified from JD!")

                # TAB 3: TEXT & HIGHLIGHTS
                with tab3:
                    st.subheader("Raw Extracted Resume Text")
                    st.text_area("Full Document Text", value=parsed_data["Cleaned Text"], height=350)

                # TAB 4: EXPORT DATA
                with tab4:
                    st.subheader("Export Structured Data")
                    
                    json_output = json.dumps(updated_data, indent=2)

                    flat_data = {
                        "Name": updated_data["Name"],
                        "Email": updated_data["Email"],
                        "Phone": updated_data["Phone"],
                        "Skills": ", ".join(updated_data["Skills"]),
                        "Education Summary": "; ".join([f"{e.get('Degree','')} from {e.get('Institution','')} ({e.get('Year','')})" for e in updated_data["Education"]]),
                        "Experience Summary": "; ".join([f"{x.get('Role','')} at {x.get('Company','')} ({x.get('Duration','')})" for x in updated_data["Work Experience"]])
                    }
                    csv_df = pd.DataFrame([flat_data])

                    col_exp1, col_exp2 = st.columns(2)
                    with col_exp1:
                        st.download_button(
                            label="📥 Download JSON Format",
                            data=json_output,
                            file_name=f"{updated_data['Name'].replace(' ', '_')}_parsed.json",
                            mime="application/json",
                            use_container_width=True
                        )
                    with col_exp2:
                        st.download_button(
                            label="📥 Download CSV Format",
                            data=csv_df.to_csv(index=False),
                            file_name=f"{updated_data['Name'].replace(' ', '_')}_parsed.csv",
                            mime="text/csv",
                            use_container_width=True
                        )

                    st.markdown("##### Preview Export Table:")
                    st.dataframe(csv_df, use_container_width=True)

    # ----------------------------------------------------
    # MODE 2: BATCH RESUMES ANALYSIS
    # ----------------------------------------------------
    elif app_mode == "Batch Resumes Analysis":
        st.subheader("📂 Batch Resume Parsing")
        st.caption("Upload multiple resume files simultaneously to view a unified candidate summary table.")

        batch_files = st.file_uploader(
            "Upload multiple resumes (.pdf, .docx, .txt)",
            type=["pdf", "docx", "txt"],
            accept_multiple_files=True
        )

        if batch_files:
            results = []
            progress_bar = st.progress(0)
            status_text = st.empty()

            for i, f in enumerate(batch_files):
                status_text.text(f"Parsing ({i+1}/{len(batch_files)}): {f.name}")
                raw_txt, err = extractor.extract_raw_text(f, f.name)
                
                if err:
                    results.append({
                        "Filename": f.name,
                        "Name": "Extraction Failed",
                        "Email": "N/A",
                        "Phone": "N/A",
                        "Top Skills": "N/A",
                        "Skills Count": 0,
                        "Status": err
                    })
                else:
                    res = parser.parse_resume(raw_txt)
                    results.append({
                        "Filename": f.name,
                        "Name": res["Name"],
                        "Email": res["Email"],
                        "Phone": res["Phone"],
                        "Top Skills": ", ".join(res["Skills"][:6]),
                        "Skills Count": len(res["Skills"]),
                        "Status": "Success"
                    })

                progress_bar.progress((i + 1) / len(batch_files))

            status_text.text("Parsing completed!")
            batch_df = pd.DataFrame(results)

            st.markdown("### Combined Candidates Summary")
            st.dataframe(batch_df, use_container_width=True)

            b_json = batch_df.to_json(orient="records", indent=2)
            b_csv = batch_df.to_csv(index=False)

            c_b1, c_b2 = st.columns(2)
            with c_b1:
                st.download_button(
                    label="📥 Download Batch JSON",
                    data=b_json,
                    file_name="batch_resumes_parsed.json",
                    mime="application/json",
                    use_container_width=True
                )
            with c_b2:
                st.download_button(
                    label="📥 Download Batch CSV",
                    data=b_csv,
                    file_name="batch_resumes_parsed.csv",
                    mime="text/csv",
                    use_container_width=True
                )

    # ----------------------------------------------------
    # MODE 3: ABOUT & INTERVIEW GUIDE
    # ----------------------------------------------------
    else:
        st.subheader("🎓 Technical Explanation & Interview Guide")
        st.markdown("""
        ### Architecture & Extraction Methodology
        
        This project uses a **hybrid approach** combining rule-based regular expressions (Regex) and Statistical NLP (spaCy Named Entity Recognition) to achieve fast, offline extraction.

        #### 1. Text Extraction (`extractor.py`)
        - **PDF Parsing**: Uses `PyMuPDF` (`fitz`), which accesses PDF vector text objects directly without requiring heavy external binaries or paid OCR tools.
        - **DOCX Parsing**: Uses `python-docx` to iterate through paragraphs and embedded tables.
        
        #### 2. Clean & Preprocess (`parser.py`)
        - Text is normalized to fix character encodings (`\xa0`), unify line breaks, and eliminate excessive whitespace.

        #### 3. Information Extraction Techniques
        - **Candidate Name**: Leverages spaCy's statistical NER model (`en_core_web_sm`) looking for `PERSON` entities in the top section of the resume, augmented with top-of-page layout positional heuristics.
        - **Emails & Phones**: Extracted using validated Regular Expression patterns (`\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b`).
        - **Skills**: Matched using boundary-enforced dictionary lookup against a 60+ core tech skills database.
        - **Education & Work Experience**: Section segmentation isolates heading blocks (`EDUCATION`, `WORK EXPERIENCE`), matching degrees, institution keywords (`ORG` entities), job titles, and duration date ranges.

        ---

        ### How to Explain This in an Interview
        > *"In this project, I built an end-to-end resume parser designed for offline HR screening. Rather than relying on black-box external APIs, I combined statistical NLP (spaCy) for entity recognition with regex pattern matching for contact info and section segmentation. I also integrated an interactive Streamlit UI that allows recruiters to edit extracted data before exporting to CSV/JSON, as well as match candidate skills against target Job Descriptions."*

        ---

        ### High-Impact Extensions to Propose in Interviews
        1. **Deep Learning / Transformer Section Classifier**: Train a supervised DistilBERT or LayoutLM model to classify unstructured text blocks into sections regardless of custom heading styles.
        2. **Layout-Aware PDF Extraction**: Use LayoutLMv3 to preserve multi-column visual layouts.
        3. **Local LLM Integration**: Connect local open-weights LLMs (e.g. Llama 3 via Ollama) for zero-shot JSON extraction.
        """)

if __name__ == "__main__":
    main()
