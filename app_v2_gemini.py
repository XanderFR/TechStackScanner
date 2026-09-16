# ==========================================
# 🛠️ THE TOOLBOX (Bringing in outside helpers!)
# ==========================================

# Bringing in a notebook helper to handle data that looks like organized lists/dictionaries
import json

# Bringing in a computer helper that talks to your operating system (folders, files, paths)
import os

# Bringing in a detective tool (Regex) that looks for matching words inside long letters or texts
import re

# Bringing in a label maker that cleans up web addresses so browsers don't get confused by spaces
import urllib.parse

# Bringing in a calendar helper so our code knows what year or time it is right now
from datetime import datetime

# Bringing in a secret reader that opens hidden settings files (like password/API key vaults)
from dotenv import load_dotenv

# Bringing in Flask, which acts like a friendly waiter at a restaurant taking web orders and delivering pages
from flask import Flask, render_template, request, jsonify, send_from_directory

# Bringing in Gemini's AI brain through the LangChain helper tool
from langchain_google_genai import ChatGoogleGenerativeAI

# Bringing in a fill-in-the-blank prompt template for our AI robot
from langchain_core.prompts import PromptTemplate

# Bringing in ReportLab tools, which act like a digital printing press to make PDF storybooks
from reportlab.lib.pagesizes import letter  # Standard paper size
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer  # Pages, text blocks, and blank gaps
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle  # Crayons and font styling
from reportlab.lib import colors  # Color palette box

# Bringing in YouTube Downloader, which acts like a super-fast scout searching YouTube for videos
import yt_dlp

# Open the secret locker to load hidden keys (like your Gemini API key) into memory
load_dotenv()

# Create our main Flask web application! Think of this as opening our digital storefront
app = Flask(__name__)

# Ask the calendar helper for the current year so our search results are always fresh
CURRENT_YEAR = datetime.now().year

# Tell the computer where we want to store our printed PDF roadmaps (a folder named static/pdf_plans)
PDF_STORAGE_DIR = os.path.join(app.root_path, 'static', 'pdf_plans')


# Helper tool: Checks if a folder exists; if not, builds it out of digital Legos!
def ensure_directory_exists(path: str):
    # Make the directory on disk (parents=True, exist_ok=True means "don't crash if it already exists")
    os.makedirs(path, exist_ok=True)


# Wake up the Gemini AI model!
# temperature=0.3 means "be serious and focused" (0.0 is super strict, 1.0 is wild and creative)
llm = ChatGoogleGenerativeAI(
    model="gemini-3-flash-preview",
    temperature=0.3
)


# ==========================================
# 🤖 THE AI ROADMAP ROBOT
# ==========================================

def generate_learning_plan(job_description):
    """Asks Gemini to read a job description and write a 4-step game plan to get hired!"""

    # This is the letter/instructions we send to the AI robot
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

    # Turn the letter into a fill-in-the-blank template
    prompt = PromptTemplate.from_template(template)

    # Connect the template directly to the AI model (like plugging a game controller into a console)
    chain = prompt | llm

    # Send the job description into the template and run it through Gemini!
    response = chain.invoke({"job_description": job_description})

    # Grab the text response coming back from Gemini
    content = response.content

    # If Gemini sent back multiple puzzle pieces of text, glue them all together into one string
    if isinstance(content, list):
        text_parts = [item.get('text', '') for item in content if isinstance(item, dict) and 'text' in item]
        return "\n".join(text_parts) if text_parts else str(content)

    # Otherwise, return the text directly
    return str(content)


# ==========================================
# 🖨️ THE PDF PRINTING PRESS
# ==========================================

def save_roadmap_pdf_to_file(plan_text, filepath):
    """Takes text and turns it into a pretty PDF document saved to a file."""

    # Set up our blank PDF page with margins around the edges (like drawing borders on paper)
    doc = SimpleDocTemplate(
        filepath,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    # Get a default stylesheet (a set of pre-made crayons/fonts)
    styles = getSampleStyleSheet()

    # Create a giant blue title style for main titles
    title_style = ParagraphStyle('DocTitle', parent=styles['Heading1'], fontSize=20,
                                 textColor=colors.HexColor("#1D4ED8"), spaceAfter=12)

    # Create a dark grey heading style for section headers
    heading_style = ParagraphStyle('SectionHeading', parent=styles['Heading2'], fontSize=14,
                                   textColor=colors.HexColor("#1F2937"), spaceBefore=10, spaceAfter=6)

    # Create a clean body text style for regular sentences
    body_style = ParagraphStyle('Body', parent=styles['Normal'], fontSize=10, leading=14, spaceAfter=6)

    # The 'story' list is like stacking pages and elements onto a conveyor belt before printing
    story = [Paragraph("Career Roadmap: Rookie to Job-Ready", title_style), Spacer(1, 10)]

    # Read the AI's response line by line, like reading a story line by line
    for line in plan_text.split('\n'):
        clean_line = line.strip()

        # Skip empty lines so we don't print blank wasted space
        if not clean_line:
            continue

        # If the line starts with '# ', it's a Big Title!
        if clean_line.startswith('# '):
            story.append(Paragraph(clean_line.replace('# ', ''), title_style))
        # If it starts with '## ' or '### ', it's a Section Heading!
        elif clean_line.startswith('## '):
            story.append(Paragraph(clean_line.replace('## ', ''), heading_style))
        elif clean_line.startswith('### '):
            story.append(Paragraph(clean_line.replace('### ', ''), heading_style))
        # Otherwise, it's normal text! Turn **bold markdown** into standard HTML <b>bold</b> tags
        else:
            formatted = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', clean_line)
            story.append(Paragraph(formatted, body_style))

    # Press the "Print" button to save the entire conveyor belt of content into a PDF file on disk!
    doc.build(story)


# ==========================================
# 🔍 DETECTIVE TOOLS & YOUTUBE SCOUT
# ==========================================

def load_technologies(filepath="technologies.json"):
    """Opens our dictionary book of known technology names."""
    if not os.path.exists(filepath):
        return {}  # Return an empty book if the file doesn't exist
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def normalize_text(text):
    """Turns all letters into lowercase so 'Python' and 'python' match easily."""
    return text.lower()


def build_pattern(term):
    """Creates a word-hunting pattern so we don't accidentally match 'Java' inside 'Javascript'."""
    escaped = re.escape(term.lower())
    if len(term) <= 2:  # Short terms like "Go" or "R" need extra strict boundary checks
        return rf"(?<!\w){escaped}(?!\w)"
    return rf"\b{escaped}\b"  # Look for whole words only


def extract_technologies(text, tech_data):
    """Scans the job description and catches every tech tool mentioned!"""
    normalized_text = normalize_text(text)
    found = {}

    # Check each category (like "Languages", "Databases")
    for category, technologies in tech_data.items():
        for tech_name, metadata in technologies.items():
            pattern = build_pattern(tech_name)

            # Did we find the exact name?
            if re.search(pattern, normalized_text):
                found.setdefault(category, set()).add(tech_name)
                continue

            # If not, check its nicknames/aliases (e.g., "JS" for "JavaScript")
            for alias in metadata.get("aliases", []):
                alias_pattern = build_pattern(alias)
                if re.search(alias_pattern, normalized_text):
                    found.setdefault(category, set()).add(tech_name)
                    break

    # Sort the findings alphabetically so they look tidy
    return {cat: sorted(list(techs)) for cat, techs in found.items()}


def generate_tech_links(tech_name):
    """Builds a bundle of helpful learning links (Google, YouTube, Wikipedia, etc.) for a technology."""
    safe_name = urllib.parse.quote_plus(tech_name)  # Turn "C++" into "C%2B%2B" so links don't break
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
    """Scouts YouTube for full-length learning courses on a specific topic."""
    query = f"{topic} full course complete beginner to advanced {CURRENT_YEAR}"

    # YouTube scout settings: don't download the actual video, just get the info quietly!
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

            # Only keep videos that look like real courses
            if "course" not in title.lower() and "complete" not in title.lower():
                continue

            results.append({"title": title, "url": f"https://www.youtube.com/watch?v={video_id}"})

            # Stop once we find 5 good courses
            if len(results) == 5:
                break

    return results


# ==========================================
# 🌐 WEB ROUTES (The Restaurant Menu)
# ==========================================

# Main page route: Handles when someone visits the website or submits a job description
@app.route("/", methods=["GET", "POST"])
def index():
    tech_results = None
    learning_plan = None
    job_description = ""
    saved_filename = None

    # Did the user click the "Submit" button? (POST request)
    if request.method == "POST":
        job_description = request.form.get("job_description", "")

        # Make sure they didn't just submit blank spaces
        if job_description.strip():

            # Step 1: Use our detective tools to find all tech tools in the text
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

            # Step 2: Ask Gemini AI to generate the learning plan
            try:
                learning_plan = generate_learning_plan(job_description)

                # Step 3: Turn that plan into a PDF file saved on our computer
                ensure_directory_exists(PDF_STORAGE_DIR)
                saved_filename = "Rookie_to_Job_Ready_Roadmap.pdf"
                filepath = os.path.join(PDF_STORAGE_DIR, saved_filename)
                save_roadmap_pdf_to_file(learning_plan, filepath)

            except Exception as e:
                # If something went wrong, show the error message nicely
                learning_plan = f"Error generating plan: {str(e)}"

    # Deliver the HTML web page to the user's browser with all our fresh data!
    return render_template(
        "index_v2.html",
        tech_results=tech_results,
        learning_plan=learning_plan,
        job_description=job_description,
        saved_filename=saved_filename
    )


# API route: Serves YouTube course links when the frontend requests them for a tech button
@app.route("/get_courses/<tech>")
def get_courses(tech):
    courses = search_youtube_courses_fast(tech)
    return jsonify(courses)  # Send the results back as JSON (a format browsers love)


# Download route: Delivers the generated PDF file from our server folder to the user's computer
@app.route("/download/<filename>")
def download_saved_pdf(filename):
    return send_from_directory('static/pdf_plans', path=filename, as_attachment=True)


# ==========================================
# 🚀 LAUNCH THE APP!
# ==========================================

if __name__ == "__main__":
    # Start the local development server in debug mode (reloads automatically when code changes)
    app.run(debug=True)