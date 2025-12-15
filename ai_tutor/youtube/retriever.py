from ai_tutor.embeddings.minilm import MiniLMEmbedder
from ai_tutor.vectorstore.youtube_chroma_store import YTVectorStore


class YTRetriever:
    """
    Retrieves chunks ONLY from the selected YouTube video.
    """

    def __init__(self):
        self.embedder = MiniLMEmbedder()
        self.store = YTVectorStore()

    def retrieve(self, question: str, video_id: str):
        query_embedding = self.embedder.embed_query(question)

        return self.store.similarity_search(
            query_embedding=query_embedding,
            k=5,
            video_id=video_id
        )
