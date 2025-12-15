import re

TEXT_KEYWORDS = [
    "reading", "text", "book", "notes", "understand by reading"
]

VIDEO_KEYWORDS = [
    "video", "visual", "watch", "see", "youtube"
]

AUDIO_KEYWORDS = [
    "listen", "audio", "hearing", "spoken", "oral"
]

SPELLING_KEYWORDS = [
    "spelling", "spellings", "misspells", "writing mistakes"
]


def detect_profiles(text_concern: str):
    text = text_concern.lower()

    profiles = {
        "text": False,
        "video": False,
        "audio": False,
        "spelling": False
    }

    for kw in TEXT_KEYWORDS:
        if kw in text:
            profiles["text"] = True

    for kw in VIDEO_KEYWORDS:
        if kw in text:
            profiles["video"] = True

    for kw in AUDIO_KEYWORDS:
        if kw in text:
            profiles["audio"] = True

    for kw in SPELLING_KEYWORDS:
        if kw in text:
            profiles["spelling"] = True

    # fallback rule
    if not any(profiles.values()):
        profiles["text"] = True

    return profiles
