import os
from django.conf import settings
import chromadb
from chromadb.config import Settings


class YTVectorStore:
    def __init__(self):
        self.persist_dir = os.path.join(
            settings.BASE_DIR,
            "chroma_db",
            "youtube"
        )
        os.makedirs(self.persist_dir, exist_ok=True)

        self.client = chromadb.Client(
            Settings(
                persist_directory=self.persist_dir,
                anonymized_telemetry=False
            )
        )

        self.collection = self.client.get_or_create_collection(
            name="youtube_videos"
        )

    def add_chunks(self, chunks, embeddings):
        ids = [
            f"{c['metadata']['video_id']}_{c['metadata']['chunk_id']}"
            for c in chunks
        ]

        self.collection.add(
            ids=ids,
            documents=[c["content"] for c in chunks],
            metadatas=[c["metadata"] for c in chunks],
            embeddings=embeddings
        )

        print(f"✅ Stored {len(chunks)} YouTube chunks")

    def similarity_search(self, query_embedding, k=5, video_id=None):
        where = {}
        if video_id:
            where["video_id"] = video_id

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=k,
            where=where
        )

        return [
            {
                "content": d,
                "metadata": m,
                "distance": dist
            }
            for d, m, dist in zip(
                results["documents"][0],
                results["metadatas"][0],
                results["distances"][0]
            )
        ]

    def count(self):
        return self.collection.count()
