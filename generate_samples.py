"""Generate 8 dummy resumes (3 TXT, 3 PDF, 2 DOCX) into the resumes/ folder."""
from pathlib import Path

from docx import Document
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

OUT = Path("resumes")

# (filename, format, content). Content is deliberately varied for testing.
RESUMES = [
    ("resume_john_doe", "pdf", """John Doe
Email: john.doe@example.com | Phone: +1 555 0101

SKILLS
Python, Django, PostgreSQL, Docker, AWS, REST APIs

EXPERIENCE
Senior Backend Engineer, TechNova (2019 - Present)
- Built data pipelines in Python processing 2M records per day
- Led migration of monolith to microservices on AWS
Software Engineer, CloudWorks (2016 - 2019)
- Developed Python and Django web services for 50k users

EDUCATION
B.Sc. Computer Science, State University, 2016"""),

    ("resume_priya_sharma", "docx", """Priya Sharma
Email: priya.sharma@example.com | Phone: +91 98000 11111

SKILLS
Python, Pandas, NumPy, SQL, Tableau, Excel

EXPERIENCE
Data Analyst, InsightCorp (2020 - Present)
- Automated weekly reports using Python and Pandas
- Built Tableau dashboards used by 3 business teams
Junior Analyst, DataHub (2018 - 2020)
- Cleaned and analyzed sales datasets with SQL

EDUCATION
B.Tech Information Technology, 2018"""),

    ("resume_amit_verma", "txt", """Amit Verma
Email: amit.verma@example.com | Phone: +91 97000 22222

SKILLS
Java, Spring Boot, Hibernate, MySQL, Maven, JUnit

EXPERIENCE
Java Developer, FinSoft (2017 - Present)
- Developed banking APIs using Java and Spring Boot
- Improved query performance in MySQL by 40 percent
Trainee Engineer, CodeBase (2016 - 2017)
- Wrote unit tests with JUnit

EDUCATION
B.E. Computer Engineering, 2016"""),

    ("resume_sara_khan", "pdf", """Sara Khan
Email: sara.khan@example.com | Phone: +44 7700 900123

SKILLS
JavaScript, TypeScript, React, Node.js, HTML, CSS

EXPERIENCE
Frontend Developer, PixelWorks (2021 - Present)
- Built responsive React interfaces for e-commerce clients
- Reduced page load time by 35 percent
Web Intern, StartupHub (2020 - 2021)
- Created landing pages with HTML, CSS and JavaScript

EDUCATION
B.A. Digital Media, 2020"""),

    ("resume_rahul_mehta", "txt", """Rahul Mehta
Email: rahul.mehta@example.com | Phone: +91 96000 33333

SKILLS
automation, scripting, linux, bash, git

EXPERIENCE
DevOps Engineer, InfraLabs (2018 - Present)
- Wrote deployment scripts in python and bash to automate releases
- Managed linux servers and CI pipelines
- Used python for log analysis and monitoring alerts

EDUCATION
B.Sc. Information Systems, 2018"""),

    ("resume_emily_chen", "docx", """Emily Chen
Email: emily.chen@example.com | Phone: +1 555 0188

SKILLS
Python, PyTorch, scikit-learn, SQL, Machine Learning, NLP

EXPERIENCE
Machine Learning Engineer, DeepSight AI (2020 - Present)
- Trained NLP models in Python for document classification
- Deployed models as REST services
Research Assistant, State University (2018 - 2020)
- Published 2 papers on text classification

EDUCATION
M.S. Computer Science, 2020
B.S. Mathematics, 2018"""),

    ("resume_neha_gupta", "pdf", """Neha Gupta
Email: neha.gupta@example.com | Phone: +91 95000 44444

OBJECTIVE
Fresh graduate looking for an entry-level software role.

SKILLS
C++, HTML, CSS, Basic SQL, MS Office

EXPERIENCE
No professional experience yet.

PROJECTS
- Library Management System (C++ console app)
- Personal portfolio website (HTML and CSS)

EDUCATION
B.Tech Computer Science, 2026 (CGPA 8.2)"""),

    ("resume_david_lee", "txt", """


DAVID    LEE



   * * * * * * * * * * * * * * * *
Email:    david.lee@example.com


>>> SKILLS <<<
  • Go     • Kubernetes     • SQL
  ◦ Terraform   ◦ Linux




EXPERIENCE   ----------------------
   ► Platform Engineer @ CloudBase (2019 - now)
         ✔ Managed Kubernetes clusters
         ✔ Wrote Terraform modules



EDUCATION: B.Sc. Computing, 2019


"""),
]


def write_txt(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")


def write_docx(path: Path, text: str) -> None:
    doc = Document()
    for line in text.split("\n"):
        doc.add_paragraph(line)
    doc.save(path)


def write_pdf(path: Path, text: str) -> None:
    c = canvas.Canvas(str(path), pagesize=A4)
    _, height = A4
    y = height - 60
    c.setFont("Helvetica", 11)
    for line in text.split("\n"):
        c.drawString(50, y, line)
        y -= 16
    c.save()


WRITERS = {"txt": write_txt, "docx": write_docx, "pdf": write_pdf}


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for name, fmt, text in RESUMES:
        path = OUT / f"{name}.{fmt}"
        WRITERS[fmt](path, text)
        print(f"Created {path}")
    print(f"\nDone: {len(RESUMES)} resumes in {OUT}/")


if __name__ == "__main__":
    main()