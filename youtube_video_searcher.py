import yt_dlp  # This is a tool that helps us talk to YouTube and search for videos
from datetime import datetime  # This lets us ask the computer what year it is right now


CURRENT_YEAR = datetime.now().year
# This asks the computer: "Hey, what year is it right now?"
# We store that number (like 2026) inside CURRENT_YEAR
# So our search will always look for courses from THIS year automatically


def search_youtube_courses_fast(topic, max_results=10):
    # This is a function (a reusable machine).
    # You give it a topic (like "Python")
    # It gives you back a list of YouTube courses about that topic.

    query = f"{topic} full course complete beginner to advanced {CURRENT_YEAR}"
    # This builds a search sentence.
    # Example: "Python full course complete beginner to advanced 2026"
    # It combines:
    # - the topic you typed
    # - some helpful keywords
    # - the current year

    ydl_opts = {
        "quiet": True,          # Don't print a bunch of messy text in the console
        "extract_flat": True,   # Make it FAST by only grabbing basic info (not full details)
        "skip_download": True   # Do NOT download the video, we only want info about it
    }

    results = []
    # This is an empty basket.
    # We will put good course videos inside this basket.

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        # This opens the YouTube tool using our options above.

        # Search for the videos
        search = ydl.extract_info(
            f"ytsearch{max_results}:{query}",
            download=False
        )
        # This tells YouTube:
        # "Search for up to max_results videos using this query."
        # Example: ytsearch10:Python full course 2026
        # We are NOT downloading anything.

        # Loop through the search results list
        for entry in search.get("entries", []):
            # This means:
            # "Go through each video result one by one."

            if not entry:
                continue
            # If something is empty or broken, skip it.

            # Get the video name and its unique alphanumeric sequence that appears at the end of the youtube url
            title = entry.get("title", "")
            video_id = entry.get("id")
            # Every YouTube video has:
            # - a title (the name of the video)
            # - a video_id (the special code in the URL)
            # Example:
            # https://www.youtube.com/watch?v=ABC123XYZ
            # "ABC123XYZ" is the video_id

            # Light keyword filtering, run a name check
            title_lower = title.lower()
            # This makes the title all lowercase
            # So we can check words without worrying about capital letters

            if "course" not in title_lower and "complete" not in title_lower:
                continue
            # If the video title does NOT contain the word
            # "course" AND does NOT contain "complete"
            # then we skip it.
            # This helps remove random videos like:
            # "Python tip #3"

            # Add the course video to the list of approved results in the following format
            results.append({
                "title": title,
                "url": f"https://www.youtube.com/watch?v={video_id}"
            })
            # If the video passed our checks,
            # we add it to our basket (results list).
            # We store:
            # - the title
            # - the full YouTube link we built using video_id

            # Limit to top 5
            if len(results) == 5:
                break
            # If we already found 5 good course videos,
            # stop searching more.
            # This keeps things fast and clean.

    return results
    # When the function is done,
    # give back the basket of good videos.


results = search_youtube_courses_fast("Python")
# This runs our function.
# It searches YouTube for Python courses.
# The result is saved inside the variable called "results".

# Prints the video title and url
for item in results:
    print(item)
    # Go through each video in our basket
    # and print it on the screen.