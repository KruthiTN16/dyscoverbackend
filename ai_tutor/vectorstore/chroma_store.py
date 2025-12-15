# ai_tutor/vectorstore/chroma_store.py

import os
from django.conf import settings
import chromadb
from chromadb.config import Settings


class NCERTVectorStore:
    """
    Persistent ChromaDB store for NCERT Class 7 Science content.
    """

    COLLECTION_NAME = "ncert_class7_science"

    def __init__(self):
        """
        Initialize a persistent ChromaDB client.
        Data is stored under:
        <BASE_DIR>/chroma_db/
        """

        self.persist_dir = os.path.join(settings.BASE_DIR, "chroma_db")
        os.makedirs(self.persist_dir, exist_ok=True)

        # ✅ Correct persistent client (NOT in-memory)
        self.client = chromadb.PersistentClient(
            path=self.persist_dir,
            settings=Settings(
                anonymized_telemetry=False
            )
        )

        # One collection for NCERT Class 7 Science
        self.collection = self.client.get_or_create_collection(
            name=self.COLLECTION_NAME
        )

    # --------------------------------------------------
    # ADD CHUNKS
    # --------------------------------------------------
    def add_chunks(self, chunks, embeddings):
        """
        Store chunked NCERT text and embeddings into ChromaDB
        """

        if not chunks:
            return

        ids = [
            f"ch{c['metadata'].get('chapter', 'X')}_chunk{c['metadata'].get('chunk_id', i)}"
            for i, c in enumerate(chunks)
        ]

        documents = [c["content"] for c in chunks]
        metadatas = [c["metadata"] for c in chunks]

        self.collection.add(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
            embeddings=embeddings
        )

        print(f"✅ Stored {len(chunks)} NCERT chunks in ChromaDB")

    # --------------------------------------------------
    # SIMILARITY SEARCH
    # --------------------------------------------------
    def similarity_search(self, query_embedding, k=5):
        """
        Retrieve top-k semantically similar NCERT chunks
        """

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=k
        )

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]

        return [
            {
                "content": doc,
                "metadata": meta
            }
            for doc, meta in zip(documents, metadatas)
        ]

    # --------------------------------------------------
    # DEBUG / INSPECTION
    # --------------------------------------------------
    def count(self):
        """
        Return total number of stored chunks
        """
        return self.collection.count()
