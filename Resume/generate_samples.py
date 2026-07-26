"""
generate_samples.py
-------------------
Script to generate sample dummy resumes in .docx and .txt format for immediate testing.
"""

import os
import docx

def create_sample_resumes():
    output_dir = "sample_resumes"
    os.makedirs(output_dir, exist_ok=True)

    # 1. Sample Software Engineer Resume (DOCX)
    doc1 = docx.Document()
    doc1.add_heading("ALEX MORGAN", level=0)
    doc1.add_paragraph("Email: alex.morgan@email.com | Phone: (555) 019-2834 | San Francisco, CA")
    
    doc1.add_heading("PROFESSIONAL SUMMARY", level=1)
    doc1.add_paragraph("Results-driven Software Engineer with 4 years of experience building scalable web applications, REST APIs, and cloud services using Python, React, and AWS.")

    doc1.add_heading("SKILLS", level=1)
    doc1.add_paragraph("Languages: Python, JavaScript, TypeScript, SQL, HTML, CSS\nFrameworks: Django, FastAPI, React, Node.js, Streamlit\nDatabases & Tools: PostgreSQL, MongoDB, Docker, Git, AWS, CI/CD")

    doc1.add_heading("WORK EXPERIENCE", level=1)
    p1 = doc1.add_paragraph()
    p1.add_run("Senior Software Engineer ").bold = True
    p1.add_run("at TechCorp Solutions (Jan 2022 - Present)\n")
    p1.add_run("• Developed high-throughput microservices in Python and FastAPI handling 2M daily requests.\n• Integrated PostgreSQL and Redis caching, reducing API latency by 35%.")

    p2 = doc1.add_paragraph()
    p2.add_run("Full Stack Developer ").bold = True
    p2.add_run("at WebInnovate Inc. (Jun 2020 - Dec 2021)\n")
    p2.add_run("• Built responsive frontend interfaces using React, Redux, and Tailwind CSS.\n• Deployed containerized applications using Docker and AWS EC2.")

    doc1.add_heading("EDUCATION", level=1)
    p3 = doc1.add_paragraph()
    p3.add_run("Bachelor of Science in Computer Science\n").bold = True
    p3.add_run("University of California, Berkeley | 2016 - 2020")

    file1 = os.path.join(output_dir, "sample_software_engineer.docx")
    doc1.save(file1)
    print(f"Created: {file1}")

    # 2. Sample Data Scientist Resume (DOCX)
    doc2 = docx.Document()
    doc2.add_heading("PRIYA SHARMA", level=0)
    doc2.add_paragraph("Email: priya.sharma@example.com | Phone: +91 98765 43210 | Bangalore, India")
    
    doc2.add_heading("SUMMARY", level=1)
    doc2.add_paragraph("Data Scientist specializing in Machine Learning, Natural Language Processing, and Predictive Modeling with PyTorch, Scikit-Learn, and SQL.")

    doc2.add_heading("SKILLS", level=1)
    doc2.add_paragraph("Python, R, SQL, PyTorch, TensorFlow, Scikit-Learn, Pandas, NumPy, NLP, Tableau, Docker, Git, Problem Solving, Communication")

    doc2.add_heading("PROFESSIONAL EXPERIENCE", level=1)
    p4 = doc2.add_paragraph()
    p4.add_run("Data Scientist ").bold = True
    p4.add_run("at Analytics Hub (Aug 2021 - Present)\n")
    p4.add_run("• Built NLP sentiment analysis models using SpaCy and Transformers for customer feedback.\n• Trained Random Forest and XGBoost classification models to predict user churn.")

    doc2.add_heading("EDUCATION", level=1)
    p5 = doc2.add_paragraph()
    p5.add_run("Master of Science in Data Science\n").bold = True
    p5.add_run("Indian Institute of Technology | 2019 - 2021")

    file2 = os.path.join(output_dir, "sample_data_scientist.docx")
    doc2.save(file2)
    print(f"Created: {file2}")

    # 3. Sample Project Manager Resume (TXT)
    txt_content = """DAVID MILLER
Email: david.miller@projectworks.com
Phone: +1-415-555-0149
Location: New York, NY

PROFESSIONAL SUMMARY
Experienced Project Manager with 5+ years of expertise leading Agile product development, cross-functional collaboration, and software delivery.

SKILLS
Project Management, Agile, Scrum, Jira, Leadership, Communication, Time Management, Problem Solving, Risk Management, Python, SQL

WORK EXPERIENCE
Project Manager at Apex Enterprise (Feb 2021 - Present)
- Managed cross-functional engineering teams delivering cloud enterprise software on schedule.
- Standardized Agile sprint rituals and improved team delivery velocity by 25%.

Scrum Master at NextGen Tech (May 2018 - Jan 2021)
- Facilitated daily standups, sprint planning, and retrospective meetings for 3 engineering squads.

EDUCATION
Bachelor of Business Administration (BBA)
New York University | 2014 - 2018
"""
    file3 = os.path.join(output_dir, "sample_project_manager.txt")
    with open(file3, "w", encoding="utf-8") as f:
        f.write(txt_content)
    print(f"Created: {file3}")

if __name__ == "__main__":
    create_sample_resumes()
