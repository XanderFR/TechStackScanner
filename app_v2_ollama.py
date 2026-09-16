import json
import os
import re
import urllib.parse
from datetime import datetime

from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify, send_from_directory

# LangChain Ollama Integration
from langchain_ollama import ChatOllama
from langchain_core.prompts import PromptTemplate

# ReportLab for Dynamic PDF Generation
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

import yt_dlp

load_dotenv()

app = Flask(__name__)
CURRENT_YEAR = datetime.now().year

# Define server-side directory for static PDF storage
PDF_STORAGE_DIR = os.path.join(app.root_path, 'static', 'pdf_plans')


def ensure_directory_exists(path: str):
    """Ensures that the specified directory path exists."""
    os.makedirs(path, exist_ok=True)


# Initialize Ollama model via LangChain
llm = ChatOllama(
    model="qwen2.5",
    temperature=0.3
)

# -------------------------
# OLLAMA AI ROADMAP AGENT
# -------------------------

def generate_learning_plan(job_description):
    """Uses LangChain and Ollama (Qwen2.5) to create a structured learning plan."""
    template = """
    You are an expert technical career coach. Analyze the following job description and create a 
    structured, step-by-step 'Rookie to Job-Ready' learning roadmap.

    Format your output cleanly using Markdown with these explicit sections:

    # Target Role Overview
    Briefly summarize the role and target experience level based on the description.

    # Phase 1: Foundations (Weeks 1-3)
    Core programming languages, essential concepts, and tools to learn first.

    # Phase 2: Core Technologies & Frameworks (Weeks 4-7)
    Deep dive into the specific frameworks, databases, and core libraries required.

    # Phase 3: Hands-On Portfolio Projects (Weeks 8-10)
    2 distinct project ideas that simulate real tasks from this job description.

    # Phase 4: Interview Prep & Advanced Topics (Weeks 11-12)
    System design, testing, deployment, and common technical interview topics for this stack.

    Job Description:
    {job_description}
    """

    prompt = PromptTemplate.from_template(template)
    chain = prompt | llm

    response = chain.invoke({"job_description": job_description})

    content = response.content
    if isinstance(content, list):
        text_parts = [item.get('text', '') for item in content if isinstance(item, dict) and 'text' in item]
        return "\n".join(text_parts) if text_parts else str(content)

    return str(content)


# -------------------------
# REPORTLAB PDF GENERATOR
# -------------------------

def save_roadmap_pdf_to_file(plan_text, filepath):
    """Generates PDF using ReportLab and saves it to disk."""
    doc = SimpleDocTemplate(
        filepath,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'DocTitle', parent=styles['Heading1'], fontSize=18,
        textColor=colors.HexColor("#1D4ED8"), spaceAfter=10
    )
    h1_style = ParagraphStyle(
        'SectionH1', parent=styles['Heading2'], fontSize=14,
        textColor=colors.HexColor("#1E3A8A"), spaceBefore=12, spaceAfter=6
    )
    h2_style = ParagraphStyle(
        'SectionH2', parent=styles['Heading3'], fontSize=12,
        textColor=colors.HexColor("#1F2937"), spaceBefore=8, spaceAfter=4
    )
    body_style = ParagraphStyle(
        'Body', parent=styles['Normal'], fontSize=10, leading=14, spaceAfter=4
    )
    bullet_style = ParagraphStyle(
        'BulletBody', parent=body_style, leftIndent=15, firstLineIndent=-10
    )

    story = [Paragraph("Career Roadmap: Rookie to Job-Ready", title_style), Spacer(1, 10)]

    for line in plan_text.split('\n'):
        clean_line = line.strip()
        if not clean_line:
            continue

        if clean_line.startswith('# '):
            story.append(Paragraph(clean_line.replace('# ', ''), h1_style))
        elif clean_line.startswith('## '):
            story.append(Paragraph(clean_line.replace('## ', ''), h1_style))
        elif clean_line.startswith('### '):
            story.append(Paragraph(clean_line.replace('### ', ''), h2_style))
        elif clean_line.startswith('- ') or clean_line.startswith('* '):
            formatted = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', clean_line[2:])
            story.append(Paragraph(f"• {formatted}", bullet_style))
        else:
            formatted = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', clean_line)
            story.append(Paragraph(formatted, body_style))

    doc.build(story)


# -------------------------
# REGEX & YOUTUBE UTILITIES
# -------------------------

def load_technologies(filepath="technologies.json"):
    if not os.path.exists(filepath):
        return {}
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def normalize_text(text):
    return text.lower()


def build_pattern(term):
    escaped = re.escape(term.lower())
    if len(term) <= 2:
        return rf"(?<!\w){escaped}(?!\w)"
    return rf"\b{escaped}\b"


def extract_technologies(text, tech_data):
    normalized_text = normalize_text(text)
    found = {}
    for category, technologies in tech_data.items():
        for tech_name, metadata in technologies.items():
            pattern = build_pattern(tech_name)
            if re.search(pattern, normalized_text):
                found.setdefault(category, set()).add(tech_name)
                continue
            for alias in metadata.get("aliases", []):
                alias_pattern = build_pattern(alias)
                if re.search(alias_pattern, normalized_text):
                    found.setdefault(category, set()).add(tech_name)
                    break
    return {cat: sorted(list(techs)) for cat, techs in found.items()}


def generate_tech_links(tech_name):
    safe_name = urllib.parse.quote_plus(tech_name)
    wiki_name = urllib.parse.quote(tech_name.replace(" ", "_"))
    return {
        "google": f"https://www.google.com/search?q={safe_name}",
        "wikipedia": f"https://en.wikipedia.org/wiki/{wiki_name}",
        "youtube_search": f"https://www.youtube.com/results?search_query={safe_name}+full+course+complete+beginner+to+advanced+{CURRENT_YEAR}",
        "udemy": f"https://www.udemy.com/courses/search/?q={safe_name}",
        "coursera": f"https://www.coursera.org/search?query={safe_name}",
        "edx": f"https://www.edx.org/search?q={safe_name}"
    }


def search_youtube_courses_fast(topic, max_results=10):
    query = f"{topic} full course complete beginner to advanced {CURRENT_YEAR}"
    ydl_opts = {"quiet": True, "extract_flat": True, "skip_download": True}
    results = []
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        search = ydl.extract_info(f"ytsearch{max_results}:{query}", download=False)
        for entry in search.get("entries", []):
            if not entry:
                continue
            title = entry.get("title", "")
            video_id = entry.get("id")
            if not video_id:
                continue
            if "course" not in title.lower() and "complete" not in title.lower():
                continue
            results.append({"title": title, "url": f"https://www.youtube.com/watch?v={video_id}"})
            if len(results) == 5:
                break
    return results


# -------------------------
# ROUTES
# -------------------------

@app.route("/", methods=["GET", "POST"])
def index():
    tech_results = None
    learning_plan = None
    job_description = ""
    saved_filename = None

    if request.method == "POST":
        job_description = request.form.get("job_description", "")

        if job_description.strip():
            # 1. Regex Tech Extraction
            tech_data = load_technologies()
            extracted = extract_technologies(job_description, tech_data)
            tech_results = {}
            for category, techs in extracted.items():
                tech_results[category] = []
                for tech in techs:
                    tech_results[category].append({
                        "name": tech,
                        "links": generate_tech_links(tech)
                    })

            # 2. Ollama Qwen AI Roadmap Generation
            try:
                learning_plan = generate_learning_plan(job_description)

                # 3. Save PDF to static directory
                ensure_directory_exists(PDF_STORAGE_DIR)
                saved_filename = "Rookie_to_Job_Ready_Roadmap.pdf"
                filepath = os.path.join(PDF_STORAGE_DIR, saved_filename)
                save_roadmap_pdf_to_file(learning_plan, filepath)
            except Exception as e:
                learning_plan = f"Error generating plan: {str(e)}"

    return render_template(
        "index_v2.html",
        tech_results=tech_results,
        learning_plan=learning_plan,
        job_description=job_description,
        saved_filename=saved_filename
    )


@app.route("/get_courses/<tech>")
def get_courses(tech):
    courses = search_youtube_courses_fast(tech)
    return jsonify(courses)


@app.route("/download/<filename>")
def download_saved_pdf(filename):
    return send_from_directory(PDF_STORAGE_DIR, path=filename, as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True)