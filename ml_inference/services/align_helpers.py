# ml_inference/services/align_helpers.py
import os
import json
import joblib
import numpy as np
from django.conf import settings

BASE = os.path.join(settings.BASE_DIR, "synthetic_outputs")
FEATURE_ORDER_PATH = os.path.join(BASE, "feature_order.json")
TEXT_VECTORIZER_PATH = os.path.join(BASE, "text_vectorizer.joblib")

def load_feature_order():
    """
    Return list of canonical numeric feature names in order, e.g. ["q_1","q_2",...].
    If file missing, returns [] - caller should fallback.
    """
    if os.path.exists(FEATURE_ORDER_PATH):
        try:
            with open(FEATURE_ORDER_PATH, "r", encoding="utf-8") as fh:
                data = json.load(fh)
                if isinstance(data, list):
                    return [str(x) for x in data]
        except Exception:
            pass
    return []

def align_numeric_input(questionnaire: dict, feature_order=None):
    """
    Align incoming questionnaire dict into numpy vector using canonical feature_order.
    Accepts keys like "q1", "q_1", "1", "Q1".
    Returns (np.array(shape=(n_features,)), mapped_order_list)
    """
    feature_order = feature_order or load_feature_order()
    # normalize incoming keys into canonical q_#: value
    incoming = {}
    for k, v in (questionnaire or {}).items():
        ks = str(k).strip()
        # try to extract a trailing digit and map to q_n
        digits = "".join([c for c in ks if c.isdigit()])
        if digits:
            canon = f"q_{digits}"
        else:
            canon = ks.lower().replace(" ", "_")
        # convert value to float when possible, else 0.0
        try:
            incoming[canon] = float(v)
        except Exception:
            incoming[canon] = 0.0

    if not feature_order:
        # fallback: use sorted incoming keys
        keys = sorted(incoming.keys())
        arr = np.array([incoming.get(k, 0.0) for k in keys], dtype=float)
        return arr, keys

    aligned = []
    mapped_keys = []
    for name in feature_order:
        # try direct match first
        if name in incoming:
            aligned.append(incoming[name]); mapped_keys.append(name); continue
        # try variants: q1, q-1, 1
        alt = name.replace("_", "")
        if alt in incoming:
            aligned.append(incoming[alt]); mapped_keys.append(alt); continue
        if alt.startswith("q") and alt[1:].isdigit():
            n = alt[1:]
            for candidate in (f"q{n}", f"q-{n}", n):
                if candidate in incoming:
                    aligned.append(incoming[candidate]); mapped_keys.append(candidate); break
            else:
                aligned.append(0.0); mapped_keys.append(None)
            continue
        # case-insensitive fallback
        found = False
        for k in incoming.keys():
            if k.lower().replace("_","") == name.lower().replace("_",""):
                aligned.append(incoming[k]); mapped_keys.append(k); found = True; break
        if not found:
            aligned.append(0.0); mapped_keys.append(None)

    return np.array(aligned, dtype=float), feature_order

def load_text_vectorizer():
    """
    Load vectorizer used at training time (if saved). Return object or None.
    """
    if os.path.exists(TEXT_VECTORIZER_PATH):
        try:
            return joblib.load(TEXT_VECTORIZER_PATH)
        except Exception:
            try:
                return joblib.load(TEXT_VECTORIZER_PATH, mmap_mode=None)
            except Exception:
                return None
    return None

def build_fusion_input(numeric_norm: np.ndarray, free_text: str):
    """
    Return 2D numpy array shaped (1, n_fusion_features) by concatenating numeric_norm (1,N)
    with text features from the saved vectorizer (1,M). If vectorizer missing, returns numeric array.
    """
    num_arr = numeric_norm.reshape(1, -1) if (numeric_norm is not None and numeric_norm.size) else np.zeros((1, 0))
    vec = load_text_vectorizer()
    if vec is None:
        return num_arr

    try:
        tf = vec.transform([free_text])
        try:
            text_arr = tf.toarray().reshape(1, -1)
        except Exception:
            text_arr = np.asarray(tf).reshape(1, -1)
    except Exception:
        # fallback: attempt to infer vocabulary size
        try:
            vocab = getattr(vec, "vocabulary_", None)
            if vocab is not None:
                text_arr = np.zeros((1, len(vocab)))
            else:
                # try get feature_names_out
                sz = getattr(vec, "get_feature_names_out", None)
                if callable(sz):
                    text_arr = np.zeros((1, len(vec.get_feature_names_out())))
                else:
                    text_arr = np.zeros((1, 1))
        except Exception:
            text_arr = np.zeros((1, 1))

    return np.hstack([num_arr, text_arr])
