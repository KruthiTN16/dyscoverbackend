# ai_tutor/youtube/video_recommender.py

from collections import defaultdict
from ai_tutor.youtube.retriever import YTRetriever


class YouTubeVideoRecommender:
    def __init__(self):
        self.retriever = YTRetriever(top_k=15)

    def recommend(self, question: str, top_n=3):
        """
        Returns top-N YouTube video suggestions for a question
        """
        chunks = self.retriever.retrieve(question)

        video_scores = defaultdict(list)
        video_meta = {}

        for c in chunks:
            video_id = c["metadata"]["video_id"]
            video_scores[video_id].append(c["distance"])
            video_meta[video_id] = c["metadata"]

        ranked_videos = sorted(
            video_scores.items(),
            key=lambda x: sum(x[1]) / len(x[1])
        )

        recommendations = []

        for video_id, distances in ranked_videos[:top_n]:
            recommendations.append({
                "video_id": video_id,
                "chapter": video_meta[video_id]["chapter"],
                "chapter_name": video_meta[video_id]["chapter_name"],
                "avg_distance": round(sum(distances) / len(distances), 3),
                "youtube_url": f"https://www.youtube.com/watch?v={video_id}"
            })

        return recommendations
