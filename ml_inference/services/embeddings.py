# ml_inference/services/embeddings.py
import os
import joblib
import numpy as np
from django.conf import settings

BASE = os.path.join(settings.BASE_DIR, "synthetic_outputs")
TFIDF_ARTIFACT = os.path.join(BASE, "text_vectorizer.joblib")
SENTENCE_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"  # small & fast

# lazy singletons
_sentence_model = None
_tfidf_vectorizer = None

def _try_load_tfidf():
    global _tfidf_vectorizer
    if _tfidf_vectorizer is None:
        try:
            if os.path.exists(TFIDF_ARTIFACT):
                _tfidf_vectorizer = joblib.load(TFIDF_ARTIFACT)
        except Exception:
            _tfidf_vectorizer = None
    return _tfidf_vectorizer

def _try_load_sentence_model():
    global _sentence_model
    if _sentence_model is None:
        try:
            from sentence_transformers import SentenceTransformer
            _sentence_model = SentenceTransformer(SENTENCE_MODEL_NAME)
        except Exception:
            _sentence_model = None
    return _sentence_model

def embed_text(text: str) -> dict:
    """
    Returns:
      {
        "embedding": np.ndarray or None,
        "source": "sentence-transformer" | "tfidf" | "zero",
        "dim": int
      }
    """
    txt = (text or "").strip()
    if not txt:
        return {"embedding": None, "source": "empty", "dim": 0}

    # 1) try SentenceTransformer
    sm = _try_load_sentence_model()
    if sm is not None:
        try:
            emb = sm.encode([txt], convert_to_numpy=True)[0]
            return {"embedding": emb, "source": "sentence-transformer", "dim": int(emb.shape[0])}
        except Exception:
            pass

    # 2) fallback: TF-IDF vectorizer loaded from your artifact (dense representation)
    vec = _try_load_tfidf()
    if vec is not None:
        try:
            v = vec.transform([txt])
            try:
                arr = np.asarray(v.toarray()).reshape(-1)
            except Exception:
                arr = np.asarray(v).reshape(-1)
            return {"embedding": arr, "source": "tfidf", "dim": int(arr.shape[0])}
        except Exception:
            pass

    # 3) final fallback: zeros (1-d)
    return {"embedding": np.zeros(1, dtype=float), "source": "zero", "dim": 1}
