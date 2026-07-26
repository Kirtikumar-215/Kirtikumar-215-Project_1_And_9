"""
parser.py
---------
NLP and Regex parsing engine to extract structured fields from raw resume text:
- Candidate Name (spaCy PERSON NER + Header Heuristics)
- Email Address (Regex)
- Phone Number (Regex)
- Skills (Categorized Dictionary & Boundary Pattern Matching)
- Education (Degree, Institution, Graduation Year)
- Work Experience (Company, Role, Duration)
- Job Description Skill Matching Utility
"""

import re
import spacy

# Load spaCy NLP Model (en_core_web_sm)
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    nlp = None

# Comprehensive Predefined Skills Dictionary
SKILLS_DB = {
    "Programming Languages": [
        "Python", "Java", "C", "C++", "C#", "JavaScript", "TypeScript", "Go", "Golang",
        "Rust", "Ruby", "PHP", "Swift", "Kotlin", "R", "Scala", "Dart", "Perl", "HTML", "CSS"
    ],
    "Frameworks & Libraries": [
        "React", "React Native", "Angular", "Vue.js", "Next.js", "Django", "Flask", "FastAPI",
        "Spring Boot", "Express.js", "Node.js", "TensorFlow", "PyTorch", "Keras", "Scikit-Learn",
        "Pandas", "NumPy", "Matplotlib", "Seaborn", "Streamlit", "Tailwind CSS", "Bootstrap"
    ],
    "Databases": [
        "SQL", "MySQL", "PostgreSQL", "MongoDB", "SQLite", "Oracle", "Redis", "Cassandra",
        "DynamoDB", "Firebase", "Elasticsearch", "Neo4j"
    ],
    "Cloud & DevOps": [
        "AWS", "Amazon Web Services", "Azure", "Google Cloud Platform", "GCP", "Docker",
        "Kubernetes", "CI/CD", "Git", "GitHub", "GitLab", "Jenkins", "Terraform", "Linux", "Unix"
    ],
    "Concepts & Methodologies": [
        "REST API", "GraphQL", "Microservices", "Agile", "Scrum", "Object-Oriented Programming",
        "Data Structures", "Algorithms", "Machine Learning", "Deep Learning", "NLP",
        "Natural Language Processing", "Computer Vision", "Data Analytics", "System Design"
    ],
    "Soft Skills": [
        "Communication", "Leadership", "Teamwork", "Problem Solving", "Critical Thinking",
        "Time Management", "Adaptability", "Collaboration", "Project Management"
    ]
}

# Flatten skills list for direct lookups
FLAT_SKILLS = [skill for sublist in SKILLS_DB.values() for skill in sublist]


def clean_text(text: str) -> str:
    """
    Clean and normalize raw text extracted from documents.
    """
    if not text:
        return ""
    # Replace carriage returns and non-breaking spaces
    text = text.replace('\r', '\n').replace('\xa0', ' ')
    # Remove multiple horizontal blank spaces
    text = re.sub(r'[ \t]+', ' ', text)
    # Reduce 3+ consecutive newlines into 2
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


def extract_email(text: str) -> str:
    """
    Extract email address using Regex.
    """
    pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    match = re.search(pattern, text)
    return match.group(0) if match else "Not Found"


def extract_phone(text: str) -> str:
    """
    Extract phone number using regex supporting multiple global formats.
    """
    patterns = [
        r'\+?\d{1,3}[-.\s]?\(?\d{2,4}\)?[-.\s]?\d{3,4}[-.\s]?\d{3,4}',  # International / US formats
        r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',                         # Standard US (123) 456-7890
        r'\+91[-.\s]?\d{10}',                                            # India +91 format
        r'\b\d{10}\b'                                                    # Plain 10 digit number
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            phone_str = match.group(0).strip()
            digits_only = re.sub(r'\D', '', phone_str)
            if 7 <= len(digits_only) <= 15:
                return phone_str
    return "Not Found"


def extract_name(text: str) -> str:
    """
    Extract candidate name using a combination of spaCy PERSON NER
    and top-of-resume positional heuristics.
    """
    if not text:
        return "Not Found"

    lines = [line.strip() for line in text.split('\n') if line.strip()]
    if not lines:
        return "Not Found"

    blacklist = {
        "resume", "curriculum", "vitae", "cv", "page", "contact", "email", "phone",
        "profile", "summary", "experience", "education", "skills", "projects",
        "address", "location", "linkedin", "github"
    }

    prefixes = {"mr.", "mrs.", "ms.", "dr.", "er.", "prof."}

    def clean_name_str(val: str) -> str:
        words = val.split()
        if words and words[0].lower() in prefixes:
            words = words[1:]
        return " ".join(words).title()

    # 1. Inspect top 6 lines of resume using spaCy PERSON NER
    top_block = "\n".join(lines[:6])
    if nlp:
        doc = nlp(top_block)
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                candidate_name = ent.text.strip()
                name_words = candidate_name.split()
                if 1 < len(name_words) <= 4 and all(re.match(r'^[a-zA-Z\.\-]+$', w) for w in name_words):
                    if candidate_name.lower() not in blacklist:
                        return clean_name_str(candidate_name)

    # 2. Fallback Heuristic: Pick first non-blacklisted line in top 4 lines with 2-4 alphabetic words
    for line in lines[:4]:
        if "@" in line or re.search(r'\d', line):
            continue
        words = line.split()
        if 2 <= len(words) <= 4:
            clean_words = [re.sub(r'[^a-zA-Z]', '', w) for w in words]
            if all(w.isalpha() and len(w) > 1 for w in clean_words):
                candidate_name = " ".join(clean_words)
                if candidate_name.lower() not in blacklist:
                    return clean_name_str(candidate_name)

    return "Not Found"


def extract_skills(text: str) -> list[str]:
    """
    Extract skills from text by matching against a predefined skills dictionary.
    Uses regex word boundaries to avoid false substring matches.
    """
    if not text:
        return []

    found_skills = set()
    for skill in FLAT_SKILLS:
        escaped_skill = re.escape(skill)
        pattern = r'(?:\b|(?<=\W))' + escaped_skill + r'(?:\b|(?=\W))'
        if re.search(pattern, text, re.IGNORECASE):
            found_skills.add(skill)

    return sorted(list(found_skills))


def extract_sections(text: str) -> dict[str, str]:
    """
    Helper function to split raw resume text into distinct structural sections.
    """
    sections = {
        "summary": "",
        "education": "",
        "experience": "",
        "skills": "",
        "projects": ""
    }

    patterns = {
        "education": r'(?:EDUCATION|ACADEMIC BACKGROUND|ACADEMIC QUALIFICATIONS|QUALIFICATIONS)',
        "experience": r'(?:WORK EXPERIENCE|PROFESSIONAL EXPERIENCE|EMPLOYMENT HISTORY|EXPERIENCE|WORK HISTORY)',
        "skills": r'(?:SKILLS|TECHNICAL SKILLS|CORE COMPETENCIES|AREAS OF EXPERTISE)',
        "projects": r'(?:PROJECTS|PERSONAL PROJECTS|KEY PROJECTS)',
        "summary": r'(?:SUMMARY|PROFILE|OBJECTIVE|PROFESSIONAL SUMMARY)'
    }

    lines = text.split('\n')
    section_indices = []

    for i, line in enumerate(lines):
        clean_line = line.strip().upper()
        for sec_name, pattern in patterns.items():
            if re.match(r'^' + pattern + r'[:\s]*$', clean_line):
                section_indices.append((i, sec_name))
                break

    section_indices.sort(key=lambda x: x[0])

    if not section_indices:
        sections["education"] = text
        sections["experience"] = text
        return sections

    for k in range(len(section_indices)):
        current_idx, sec_name = section_indices[k]
        next_idx = section_indices[k+1][0] if k + 1 < len(section_indices) else len(lines)
        section_content = "\n".join(lines[current_idx+1:next_idx]).strip()
        sections[sec_name] = section_content

    return sections


def extract_education(text: str) -> list[dict[str, str]]:
    """
    Extract education history (Degree, Institution, Graduation Year).
    """
    sections = extract_sections(text)
    edu_text = sections.get("education", "") or text

    degree_patterns = [
        r'\b(?:B\.?S\.?|B\.?E\.?|B\.?Tech|Bachelor(?:\'s)?(?:\s+of\s+[A-Za-z\s]+)?)\b',
        r'\b(?:M\.?S\.?|M\.?E\.?|M\.?Tech|Master(?:\'s)?(?:\s+of\s+[A-Za-z\s]+)?)\b',
        r'\b(?:Ph\.?D\.?|Doctorate|Doctor of Philosophy)\b',
        r'\b(?:M\.?B\.?A\.?|Associate(?:\'s)?|Diploma)\b'
    ]

    education_records = []
    edu_lines = [line.strip() for line in edu_text.split('\n') if line.strip()]

    for i, line in enumerate(edu_lines):
        degree_found = None
        for deg_pat in degree_patterns:
            match = re.search(deg_pat, line, re.IGNORECASE)
            if match:
                degree_found = match.group(0)
                break

        if degree_found:
            year_match = re.search(r'\b(19|20)\d{2}\b', line)
            if not year_match and i + 1 < len(edu_lines):
                year_match = re.search(r'\b(19|20)\d{2}\b', edu_lines[i+1])
            year = year_match.group(0) if year_match else "Not Found"

            institution = "Not Found"
            inst_keywords = ["University", "College", "Institute", "School", "Academy"]
            
            context_lines = [line]
            if i > 0: context_lines.append(edu_lines[i-1])
            if i + 1 < len(edu_lines): context_lines.append(edu_lines[i+1])

            for ctx in context_lines:
                for kw in inst_keywords:
                    if kw.lower() in ctx.lower():
                        institution = ctx
                        break
                if institution != "Not Found":
                    break

            if institution == "Not Found" and nlp:
                doc = nlp("\n".join(context_lines))
                for ent in doc.ents:
                    if ent.label_ == "ORG":
                        institution = ent.text
                        break

            education_records.append({
                "Degree": degree_found,
                "Institution": institution,
                "Year": year
            })

    if not education_records:
        return [{"Degree": "Not Found", "Institution": "Not Found", "Year": "Not Found"}]

    return education_records


def extract_work_experience(text: str) -> list[dict[str, str]]:
    """
    Extract work experience details (Company, Role, Duration).
    """
    sections = extract_sections(text)
    exp_text = sections.get("experience", "") or text

    date_pattern = r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4}\s*[-–to]\s*(?:Present|Current|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4}|\d{4})\b|\b(19|20)\d{2}\s*[-–to]\s*(?:Present|Current|(19|20)\d{2})\b'

    role_keywords = [
        "Software Engineer", "Developer", "Data Scientist", "Data Analyst", "Product Manager",
        "Project Manager", "Architect", "Consultant", "Intern", "Analyst", "Lead", "Manager",
        "Engineer", "Administrator", "Designer", "Specialist", "Associate", "Executive"
    ]

    exp_records = []
    lines = [line.strip() for line in exp_text.split('\n') if line.strip()]

    for i, line in enumerate(lines):
        date_match = re.search(date_pattern, line, re.IGNORECASE)
        if date_match:
            duration = date_match.group(0)
            
            role = "Not Found"
            company = "Not Found"

            search_block = lines[max(0, i-1):min(len(lines), i+2)]
            
            for block_line in search_block:
                for rkw in role_keywords:
                    if rkw.lower() in block_line.lower():
                        role = block_line
                        break
                if role != "Not Found":
                    break

            if nlp:
                doc = nlp("\n".join(search_block))
                for ent in doc.ents:
                    if ent.label_ == "ORG" and ent.text.lower() not in role.lower():
                        company = ent.text
                        break

            exp_records.append({
                "Role": role,
                "Company": company,
                "Duration": duration
            })

    if not exp_records:
        return [{"Role": "Not Found", "Company": "Not Found", "Duration": "Not Found"}]

    return exp_records


def parse_resume(raw_text: str) -> dict:
    """
    Main function to parse raw text and return a structured dictionary.
    """
    cleaned = clean_text(raw_text)
    
    name = extract_name(cleaned)
    email = extract_email(cleaned)
    phone = extract_phone(cleaned)
    skills = extract_skills(cleaned)
    education = extract_education(cleaned)
    experience = extract_work_experience(cleaned)

    return {
        "Name": name,
        "Email": email,
        "Phone": phone,
        "Skills": skills,
        "Education": education,
        "Work Experience": experience,
        "Cleaned Text": cleaned
    }


def match_job_description(resume_skills: list[str], jd_text: str) -> dict:
    """
    Calculate keyword skill overlap between resume skills and Job Description text.
    """
    if not jd_text or not jd_text.strip():
        return {
            "match_score": 0.0,
            "matched_skills": [],
            "missing_skills": [],
            "total_jd_skills": 0
        }

    jd_skills = extract_skills(jd_text)
    if not jd_skills:
        return {
            "match_score": 0.0,
            "matched_skills": [],
            "missing_skills": [],
            "total_jd_skills": 0
        }

    resume_skills_set = set(s.lower() for s in resume_skills)
    matched = [s for s in jd_skills if s.lower() in resume_skills_set]
    missing = [s for s in jd_skills if s.lower() not in resume_skills_set]

    match_score = round((len(matched) / len(jd_skills)) * 100, 1)

    return {
        "match_score": match_score,
        "matched_skills": matched,
        "missing_skills": missing,
        "total_jd_skills": len(jd_skills)
    }
