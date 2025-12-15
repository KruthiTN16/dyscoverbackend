# ai_tutor/ncert/retriever.py

from ai_tutor.embeddings.minilm import MiniLMEmbedder
from ai_tutor.vectorstore.chroma_store import NCERTVectorStore


class NCERTRetriever:
    def __init__(self, top_k=5):
        self.top_k = top_k
        self.embedder = MiniLMEmbedder()
        self.store = NCERTVectorStore()

    def retrieve(self, question: str):
        query_embedding = self.embedder.embed_query(question)

        results = self.store.collection.query(
            query_embeddings=[query_embedding],
            n_results=self.top_k
        )

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        chunks = []

        for doc, meta, dist in zip(documents, metadatas, distances):
            chunks.append({
                "content": doc,
                "metadata": meta,
                "distance": float(dist)
            })

        return chunks
