import re
import yt_dlp

from youtube_transcript_api import YouTubeTranscriptApi


def extract_video_id(url: str) -> str:
    pattern = r"(?:v=|\/)([0-9A-Za-z_-]{11}).*"
    match = re.search(pattern, url)

    if not match:
        raise ValueError("Invalid YouTube URL")

    return match.group(1)


def get_video_metadata(url: str):
    ydl_opts = {
        "quiet": True
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)

    return {
        "title": info.get("title"),
        "description": info.get("description"),
        "duration": info.get("duration"),
        "uploader": info.get("uploader"),
    }


def get_video_transcript(video_id: str):

    api = YouTubeTranscriptApi()

    fetched_transcript = api.fetch(video_id)

    return " ".join(
        [snippet.text for snippet in fetched_transcript.snippets]
    )