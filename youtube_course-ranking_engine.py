import yt_dlp  # Tool that lets us talk to YouTube
import math    # Gives us math tools (like log10)
from datetime import datetime  # Lets us ask what year it is


CURRENT_YEAR = datetime.now().year
# Ask the computer: "What year is it right now?"
# Store that number (like 2026) so we can search for recent videos.

# Search terms to help find relevant courses
KEYWORDS = [
    "full course",
    "complete course",
    "beginner to advanced",
    "from scratch",
    "zero to hero",
    "bootcamp",
    "masterclass",
    "project"
]
# These are magic phrases.
# If a video contains these words,
# it probably looks like a real course.

MIN_DURATION = 60 * 60  # 1 hour minimum
# 60 seconds × 60 minutes = 3600 seconds
# We only want long videos (at least 1 hour).

MIN_VIEWS = 5000
# If fewer than 5000 people watched it,
# maybe it's not very popular yet.


def looks_english(text):
    # This function checks if text "looks" like English.

    common_words = [" the ", " and ", " for ", " with ", " from ", " course "]
    # These are very common English words.
    # If we see them, it's probably English.

    text = f" {text.lower()} "
    # Make everything lowercase
    # Add spaces so word matching works better.

    # Check if the input text has one or more words from common_words
    return any(word in text for word in common_words)
    # If ANY common English word appears,
    # return True. Otherwise return False.


def is_english_video(info):
    # This function tries to decide:
    # "Is this video in English?"

    # 1️⃣ If explicit language field exists
    if info.get("language"):
        # If YouTube already says what language it is:
        if info.get("language") != "en":
            return False
        # If it says NOT English → reject it.

    # 2️⃣ Check captions
    captions = info.get("automatic_captions") or {}
    if captions:
        # If captions exist...
        if "en" in captions:
            return True
        # If English captions exist → good sign!

    # 3️⃣ Text heuristic fallback
    # If we still aren't sure, check title + description text.

    title = info.get("title") or ""
    description = info.get("description") or ""

    return looks_english(title + " " + description)
    # Combine title and description.
    # Ask: "Does this look like English?"


def score_video(info):
    # This function gives the video a SCORE.
    # Higher score = better video.

    views = info.get("view_count") or 0
    likes = info.get("like_count") or 0
    duration = info.get("duration") or 0
    title = (info.get("title") or "").lower()
    description = (info.get("description") or "").lower()
    upload_date = info.get("upload_date")

    # Engagement = how many viewers liked it
    engagement = (likes / views) if views else 0
    # If lots of people like compared to views,
    # that means people enjoyed it.

    # Count how many special keywords appear
    keyword_score = sum(
        kw in title or kw in description
        for kw in KEYWORDS
    )
    # If many KEYWORDS appear,
    # the score goes up.

    duration_score = min(duration / 3600, 10)
    # Convert seconds into hours.
    # Longer courses get more points.
    # But we cap it at 10 points (so 50-hour videos don't break the system).

    popularity_score = math.log10(views + 1)
    # This is smart math.
    # 1,000,000 views shouldn't be 100x better than 10,000.
    # log10 makes big numbers smaller and more balanced.

    recency_score = 0
    if upload_date:
        year = int(upload_date[:4])
        # Get the year from something like "20250212"
        if year >= CURRENT_YEAR - 2:
            recency_score = 2
        # If uploaded in the last 2 years → bonus points!

    chapters_bonus = 2 if info.get("chapters") else 0
    # If the video has chapters,
    # it's probably organized → bonus!

    # Final score = all the parts added together
    return (
        popularity_score * 2 +
        engagement * 50 +
        keyword_score * 3 +
        duration_score +
        recency_score +
        chapters_bonus
    )


def search_youtube_courses(topic, max_results=40):
    # This is the main function.
    # It searches YouTube and finds the BEST courses.

    query = f"{topic} full course complete beginner to advanced {CURRENT_YEAR}"
    # Build smart search sentence.

    ydl_opts = {
        "quiet": True,
        "extract_flat": False,  # We want FULL details (not fast mode)
        "skip_download": True   # Do NOT download the video
    }

    videos = []
    # Empty basket to store good videos.

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        search_results = ydl.extract_info(
            f"ytsearch{max_results}:{query}",
            download=False
        )
        # Ask YouTube for up to 40 results.

        for entry in search_results["entries"]:
            if not entry:
                continue

            duration = entry.get("duration") or 0
            views = entry.get("view_count") or 0

            # Hard filters (strict rules)
            if duration < MIN_DURATION:
                continue
            # If shorter than 1 hour → skip.

            if views < MIN_VIEWS:
                continue
            # If not popular enough → skip.

            if not is_english_video(entry):
                continue
            # If not English → skip.

            video_score = score_video(entry)
            # Let our judge calculate the score.

            videos.append({
                "title": entry.get("title"),
                "url": entry.get("webpage_url"),
                "duration": duration,
                "views": views,
                "likes": entry.get("like_count") or 0,
                "score": video_score
            })
            # Add video + score into basket.

    # Sort videos from the highest score to lowest
    videos.sort(key=lambda x: x["score"], reverse=True)

    top_videos = videos[:5]
    # Keep only the top 5 best ones.

    print(f"\nTop 5 English Career-Boosting Courses for: {topic}\n")

    for i, video in enumerate(top_videos, 1):
        # Print them nicely with ranking numbers.

        hours = round(video["duration"] / 3600, 2)
        # Convert seconds into hours.

        print(f"{i}. {video['title']}")
        print(f"   Duration: {hours} hours")
        print(f"   Views: {video['views']}")
        print(f"   Likes: {video['likes']}")
        print(f"   Score: {round(video['score'], 2)}")
        print(f"   URL: {video['url']}\n")


# Example usage
search_youtube_courses("python")
# Run the whole machine for Python courses.