# We are bringing in tools (libraries) that help us build our app.

from flask import Flask, render_template, request, jsonify
# Flask lets us build a website.
# render_template lets us show HTML pages.
# request lets us read what the user sends.
# jsonify turns Python data into JSON so JavaScript can read it.

import json
# This lets us read our technologies.json file.

import re
# This helps us search for words using patterns (regex).

import urllib.parse
# This helps us safely put technology names inside URLs.

import yt_dlp
# This lets us search YouTube programmatically.

from datetime import datetime
# This lets us get the current year.


# We create our Flask app.
app = Flask(__name__)

# We store the current year (like 2026).
# We use this to make our YouTube search more up-to-date.
CURRENT_YEAR = datetime.now().year


# -------------------------
# TECHNOLOGY EXTRACTION
# -------------------------

def load_technologies(filepath="technologies.json"):
    # Open the JSON file that contains all technologies.
    with open(filepath, "r", encoding="utf-8") as f:
        # Read the file and turn it into a Python dictionary.
        return json.load(f)


def normalize_text(text):
    # Convert everything to lowercase so matching is easier.
    return text.lower()


def build_pattern(term):
    # Escape special characters like C++ so regex doesn't break.
    # term.lower() → makes the term lowercase, so “Python” → “python”.
    # re.escape(...) → escapes special regex characters so they are treated literally.
    #
    # term = "C++"
    # escaped = re.escape(term.lower())
    # print(escaped)  # Output: "c\+\+"
    # + is special in regex (means “one or more”), so re.escape adds a backslash \ to treat it literally.
    escaped = re.escape(term.lower())

    # If the term is very short like "R" or "Go"
    # For short terms like "R" or "Go", we want to avoid matching them inside other words.
    if len(term) <= 2:
        # Make sure we match it exactly (not inside another word).
        # (?<!\w) → negative lookbehind: ensures there is no word character before the match.
        # {escaped} → the technology name (like r or go).
        # (?!\w) → negative lookahead: ensures there is no word character after the match.
        # So "R" will match " R " or "R," but not "Ruby", because "R" is inside another word in "Ruby".
        return rf"(?<!\w){escaped}(?!\w)"

    # For normal words, match whole words only.
    # \b → word boundary
    # Matches the edge of a word, like space, punctuation, or start/end of string.
    # Example:
    # term = "Python"
    # pattern = r"\bpython\b"
    # This matches "I love Python!" but not "CPython" (because it’s part of another word).
    #
    # r → raw string → Python ignores backslashes as escape characters. Important for regex.
    # f → f-string → allows {escaped} to be inserted dynamically.
    #
    # So: rf"\b{escaped}\b" Inserts the escaped term safely into a regex with word boundaries.
    return rf"\b{escaped}\b"


def extract_technologies(text, tech_data):
    # text → The job description (big paragraph of words)
    # tech_data → Your big technologies dictionary (the JSON you sent)

    # Turn job description into lowercase.
    normalized_text = normalize_text(text)

    # This will store what we find.
    found = {}

    # Go through every category (like Programming Languages)
    # category : technologies
    # Programming Languages : {"Python": { "aliases": [] }, "JavaScript": { "aliases": ["js"] }, ...}
    for category, technologies in tech_data.items():

        # Go through every technology inside that category
        # tech_name: metadata
        # "Python": { "aliases": [] }
        for tech_name, metadata in technologies.items():

            # Build a regex pattern for the main name.
            pattern = build_pattern(tech_name)

            # If the tech name appears in the text
            if re.search(pattern, normalized_text):
                # Add it to our results
                found.setdefault(category, set()).add(tech_name)
                continue  # Skip checking aliases

            # If not found, check its aliases
            for alias in metadata.get("aliases", []):
                alias_pattern = build_pattern(alias)

                if re.search(alias_pattern, normalized_text):
                    found.setdefault(category, set()).add(tech_name)
                    break

    # Convert sets to sorted lists before returning
    return {cat: sorted(list(techs)) for cat, techs in found.items()}


# -------------------------
# EDUCATIONAL LINKS
# -------------------------

def generate_tech_links(tech_name):
    # Turn "C++" into something safe for URLs like "C%2B%2B"
    safe_name = urllib.parse.quote_plus(tech_name)

    # Format name for Wikipedia URL
    wiki_name = urllib.parse.quote(tech_name.replace(" ", "_"))

    # Create useful learning links
    return {
        "google": f"https://www.google.com/search?q={safe_name}",
        "wikipedia": f"https://en.wikipedia.org/wiki/{wiki_name}",
        "youtube_search": f"https://www.youtube.com/results?search_query={safe_name}+full+course+complete+beginner+to+advanced+{CURRENT_YEAR}",
        "udemy": f"https://www.udemy.com/courses/search/?q={safe_name}",
        "coursera": f"https://www.coursera.org/search?query={safe_name}",
        "edx": f"https://www.edx.org/search?q={safe_name}"
    }


# -------------------------
# FAST YOUTUBE SEARCH
# -------------------------

def search_youtube_courses_fast(topic, max_results=10):
    # Build the YouTube search query.
    query = f"{topic} full course complete beginner to advanced {CURRENT_YEAR}"

    # Options for yt-dlp
    ydl_opts = {
        "quiet": True,           # Don't print extra messages
        "extract_flat": True,    # Don't fetch heavy metadata (faster)
        "skip_download": True    # Don't download videos
    }

    results = []

    # Open yt-dlp
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:

        # Search YouTube for videos
        search = ydl.extract_info(
            f"ytsearch{max_results}:{query}",
            download=False
        )

        # Loop through found videos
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

            # Save title and URL
            results.append({
                "title": title,
                "url": f"https://www.youtube.com/watch?v={video_id}"
            })

            # Stop after 5 good results
            if len(results) == 5:
                break

    return results


# -------------------------
# ROUTES (Website Pages)
# -------------------------

@app.route("/", methods=["GET", "POST"])
def index():
    # This is the main page.

    tech_results = None

    # If the user submitted the form
    if request.method == "POST":

        # Get job description from textarea
        job_description = request.form.get("job_description")

        # Load our technology database
        tech_data = load_technologies()

        # Extract technologies from the job description
        extracted = extract_technologies(job_description, tech_data)

        tech_results = {}

        # For each category
        for category, techs in extracted.items():
            tech_results[category] = []

            for tech in techs:
                tech_results[category].append({
                    "name": tech,
                    "links": generate_tech_links(tech)
                })

    # Show the webpage and send results to HTML
    return render_template("index.html", tech_results=tech_results)


@app.route("/get_courses/<tech>")
def get_courses(tech):
    # This is called by JavaScript when user clicks
    # "Load Top YouTube Courses"

    # Search YouTube
    courses = search_youtube_courses_fast(tech)

    # Send results back as JSON
    return jsonify(courses)


# This runs the app
if __name__ == "__main__":
    app.run(debug=True)