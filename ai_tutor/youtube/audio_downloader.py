import os
import subprocess
from django.conf import settings


AUDIO_DIR = os.path.join(
    settings.BASE_DIR,
    "ai_tutor",
    "youtube",
    "audio",
    "downloads"
)

os.makedirs(AUDIO_DIR, exist_ok=True)


def download_youtube_audio(video_id: str) -> str:
    """
    Downloads audio from a YouTube video using yt-dlp
    Returns absolute path to the mp3 file
    """

    output_path = os.path.join(AUDIO_DIR, f"{video_id}.mp3")

    # If already downloaded, reuse
    if os.path.exists(output_path):
        print("🎧 Audio already exists:", output_path)
        return output_path

    url = f"https://www.youtube.com/watch?v={video_id}"

    command = [
        "yt-dlp",
        "-x",
        "--audio-format", "mp3",
        "--audio-quality", "192K",
        "-o", output_path,
        url
    ]

    print("⬇️ Downloading audio:", video_id)
    subprocess.run(command, check=True)

    print("✅ Audio downloaded:", output_path)
    return output_path
