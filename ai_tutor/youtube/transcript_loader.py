from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    NoTranscriptFound,
    TranscriptsDisabled,
    VideoUnavailable,
)


class YouTubeTranscriptLoader:
    def __init__(self, video_id: str):
        self.video_id = video_id

    def load(self) -> str:
        try:
            transcript = YouTubeTranscriptApi.get_transcript(
                self.video_id,
                languages=["en"]
            )

            full_text = " ".join([t["text"] for t in transcript])
            return full_text

        except (NoTranscriptFound, TranscriptsDisabled, VideoUnavailable):
            raise RuntimeError(
                f"No captions available for video {self.video_id}"
            )
