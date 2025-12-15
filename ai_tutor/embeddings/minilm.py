from sentence_transformers import SentenceTransformer
from tqdm import tqdm


class MiniLMEmbedder:
    def __init__(self):
        self.model = SentenceTransformer("all-MiniLM-L6-v2")

    def embed_texts(self, texts):
        embeddings = self.model.encode(
            texts,
            show_progress_bar=True,
            normalize_embeddings=True
        )
        return embeddings.tolist()

    def embed_query(self, query: str):
        embedding = self.model.encode(
            query,
            normalize_embeddings=True
        )
        return embedding.tolist()
