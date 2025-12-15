# ai_tutor/youtube/video_suggester.py

import os
import requests


class YouTubeCaptionedVideoSuggester:
    def __init__(self):
        self.api_key = os.getenv("YOUTUBE_API_KEY")

        if not self.api_key:
            raise RuntimeError("YOUTUBE_API_KEY not set")

        self.search_url = "https://www.googleapis.com/youtube/v3/search"
        self.captions_url = "https://www.googleapis.com/youtube/v3/captions"

    def _has_captions(self, video_id: str) -> bool:
        resp = requests.get(
            self.captions_url,
            params={
                "part": "snippet",
                "videoId": video_id,
                "key": self.api_key
            }
        )

        if resp.status_code != 200:
            return False

        return len(resp.json().get("items", [])) > 0

    def suggest(self, query: str, max_results: int = 10, top_k: int = 3):
        resp = requests.get(
            self.search_url,
            params={
                "part": "snippet",
                "q": query,
                "type": "video",
                "maxResults": max_results,
                "key": self.api_key
            }
        )

        resp.raise_for_status()

        results = []
        for item in resp.json().get("items", []):
            video_id = item["id"]["videoId"]

            if self._has_captions(video_id):
                results.append({
                    "video_id": video_id,
                    "title": item["snippet"]["title"],
                    "youtube_url": f"https://www.youtube.com/watch?v={video_id}"
                })

            if len(results) == top_k:
                break

        return results
