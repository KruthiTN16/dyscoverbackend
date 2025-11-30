# ml_inference/services/risk_engine.py
import os
import json
import math
import joblib
import numpy as np
from typing import Tuple, List, Optional, Dict
from django.conf import settings

BASE = os.path.join(settings.BASE_DIR, "synthetic_outputs")
NUMERIC_PATH = os.path.join(BASE, "numeric_model.joblib")
TEXT_PATH = os.path.join(BASE, "text_model.joblib")
FUSION_PATH = os.path.join(BASE, "fusion_model.joblib")
FEATURE_ORDER_FILE = os.path.join(BASE, "feature_order.json")
TEXT_VECTORIZER_PATH = os.path.join(BASE, "text_vectorizer.joblib")
EXPERTS_FILE = os.path.join(BASE, "experts.json")  # optional: static expert list with {id,name,lat,lon,specialty,embedding(optional)}

# ---- lazy loaders ----
def _load_joblib(path):
    if os.path.exists(path):
        try:
            return joblib.load(path)
        except Exception:
            return joblib.load(path, mmap_mode=None)
    return None

NUMERIC_MODEL = _load_joblib(NUMERIC_PATH)
TEXT_MODEL = _load_joblib(TEXT_PATH)
FUSION_MODEL = _load_joblib(FUSION_PATH)
TEXT_VECTORIZER = _load_joblib(TEXT_VECTORIZER_PATH)

# ---- helpers ----
def _variants_for(fname: str) -> List[str]:
    """Produce tolerant key variants for matching frontend keys to canonical feature names."""
    if not fname:
        return []
    parts = []
    if fname.startswith("q_") or fname.startswith("q"):
        n = "".join([c for c in fname if c.isdigit()])
        parts = [fname, fname.replace("_", ""), f"q{n}", f"q-{n}", n]
    else:
        parts = [fname, fname.replace("_", ""), fname.replace("_","-"), fname.lower()]
    # preserve order, unique
    return list(dict.fromkeys(parts))

def _get_feature_order() -> List[str]:
    """Load canonical feature order: JSON -> model.feature_names_in_ -> []"""
    if os.path.exists(FEATURE_ORDER_FILE):
        try:
            data = json.load(open(FEATURE_ORDER_FILE))
            if isinstance(data, list) and all(isinstance(x, str) for x in data):
                return data
        except Exception:
            pass
    if NUMERIC_MODEL is not None:
        fnames = getattr(NUMERIC_MODEL, "feature_names_in_", None) or getattr(NUMERIC_MODEL, "feature_names_", None)
        if fnames is not None:
            try:
                return [str(x) for x in fnames]
            except Exception:
                pass
    return []

def _align_numeric(questionnaire: dict) -> Tuple[np.ndarray, List[str], List[str]]:
    """
    Align questionnaire dict into numpy array in canonical order.
    Returns: (arr, canonical_order, mapped_keys)
    mapped_keys is list of source keys actually used (or None entries for missing).
    Missing values filled with 0.0
    """
    order = _get_feature_order()
    if not order:
        # fallback alphabetical order of provided keys
        keys = sorted(questionnaire.keys())
        arr = np.array([float(questionnaire.get(k, 0.0)) for k in keys], dtype=float) if keys else np.array([], dtype=float)
        return arr, keys, keys

    aligned = []
    mapped = []
    for fname in order:
        val = None
        matched_key = None
        for v in _variants_for(fname):
            if v in questionnaire:
                val = questionnaire[v]
                matched_key = v
                break
        if val is None:
            # case-insensitive fallback
            for k in questionnaire.keys():
                if k.lower() == fname.lower() or k.lower().replace("_","") == fname.lower().replace("_",""):
                    val = questionnaire[k]; matched_key = k; break
        if val is None:
            aligned.append(0.0)
            mapped.append(None)
        else:
            try:
                aligned.append(float(val))
            except Exception:
                aligned.append(0.0)
            mapped.append(matched_key)
    return np.array(aligned, dtype=float), order, mapped

def _simple_sentiment(text: str) -> Dict[str, float]:
    t = (text or "").lower()
    if not t.strip():
        return {"label": "neutral", "score": 0.0}
    negative_tokens = {"not","no","cant","cannot","never","hard","difficult","strug","frustrat","avoid","worried"}
    neg_count = sum(1 for w in negative_tokens if w in t)
    polarity = -neg_count / max(1, len(t.split()))
    label = "negative" if polarity < -0.02 else "positive"
    return {"label": label, "score": float(abs(polarity))}

def embed_text(text: str) -> Dict:
    """
    Return { 'embedding': np.array or None, 'source': 'tfidf'|'model'|'none' }.
    Prefers a saved TF-IDF vectorizer (text_vectorizer.joblib), else attempts TEXT_MODEL.transform,
    else returns None.
    """
    txt = (text or "").strip()
    if not txt:
        return {"embedding": None, "source": "none"}

    # prefer saved vectorizer artifact
    if TEXT_VECTORIZER is not None:
        try:
            out = TEXT_VECTORIZER.transform([txt])
            try:
                arr = np.asarray(out.toarray()).reshape(-1)
            except Exception:
                arr = np.asarray(out).reshape(-1)
            return {"embedding": arr, "source": "tfidf"}
        except Exception:
            pass

    # try TEXT_MODEL.transform (if returns dense/sparse features)
    if TEXT_MODEL is not None:
        try:
            if hasattr(TEXT_MODEL, "transform"):
                out = TEXT_MODEL.transform([txt])
                try:
                    arr = np.asarray(out.toarray()).reshape(-1)
                except Exception:
                    arr = np.asarray(out).reshape(-1)
                return {"embedding": arr, "source": "model_transform"}
        except Exception:
            pass

    # fallback: basic character-level hand-rolled vector (NOT ideal, but safe)
    # produce tiny fingerprint of length 32
    vec = np.zeros(32, dtype=float)
    for i, ch in enumerate(txt[:256]):
        idx = ord(ch) % 32
        vec[idx] += (i + 1) * 0.01
    # normalize
    if np.linalg.norm(vec) > 0:
        vec = vec / np.linalg.norm(vec)
    return {"embedding": vec, "source": "fallback"}

def _haversine_km(lat1, lon1, lat2, lon2) -> float:
    # returns distance in kilometers
    R = 6371.0
    phi1 = math.radians(lat1); phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1); dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi/2.0)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda/2.0)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

def _cosine_sim(a: np.ndarray, b: np.ndarray) -> float:
    if a is None or b is None:
        return 0.0
    a = np.asarray(a).reshape(-1); b = np.asarray(b).reshape(-1)
    if a.size == 0 or b.size == 0:
        return 0.0
    # pad to same length if needed (simple)
    if a.size != b.size:
        m = max(a.size, b.size)
        aa = np.zeros(m); bb = np.zeros(m)
        aa[:a.size] = a; bb[:b.size] = b
        a = aa; b = bb
    denom = (np.linalg.norm(a) * np.linalg.norm(b))
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)

def _compute_urgency(numeric_proba: Optional[float], sentiment_score: float, keywords_score: float) -> float:
    """
    Combine signals into 0-1 urgency score.
    - numeric_proba: probability of highest-risk class (0..1) or None
    - sentiment_score: (0..1) from simple sentiment
    - keywords_score: (0..1) from urgent keywords
    Weights: numeric 0.5, sentiment 0.25, keywords 0.25
    """
    numeric = numeric_proba if numeric_proba is not None else 0.0
    urgency = 0.5 * numeric + 0.25 * sentiment_score + 0.25 * keywords_score
    return float(min(1.0, max(0.0, urgency)))

def _load_experts() -> List[Dict]:
    """
    Load expert list from synthetic_outputs/experts.json if present,
    else return a simple static list for demo purposes.
    Expert record schema: {
        "id","name","lat","lon","specialty","embedding"(optional list)
    }
    """
    if os.path.exists(EXPERTS_FILE):
        try:
            with open(EXPERTS_FILE, "r", encoding="utf8") as fh:
                data = json.load(fh)
                if isinstance(data, list):
                    return data
        except Exception:
            pass
    # fallback demo experts
    return [
        {"id":"expert_1","name":"Dr. A. Reader","lat":12.9716,"lon":77.5946,"specialty":"Dyslexia Assessment","embedding":None},
        {"id":"expert_2","name":"Ms. B. Tutor","lat":13.0827,"lon":80.2707,"specialty":"Reading Intervention","embedding":None},
        {"id":"expert_3","name":"Dr. C. Neuro","lat":28.6139,"lon":77.2090,"specialty":"Working Memory","embedding":None},
        {"id":"expert_4","name":"Mr. D. SLP","lat":19.0760,"lon":72.8777,"specialty":"Spelling","embedding":None},
    ]

def match_experts(
    experts: List[Dict],
    embedding: Optional[np.ndarray],
    topic: Optional[str],
    location: Optional[Dict],
    radius_km: float = 50.0,
    top_k: int = 5
) -> List[Dict]:
    """
    Simple ranking:
      score = topic_boost(0/0.4) + distance_score(0..0.4) + embedding_score(0..0.2)
    Returns sorted list of expert dicts augmented with 'score' and 'distance_km' (if location provided).
    """
    out = []
    for e in experts:
        score = 0.0
        # topic match: exact specialty contains topic(heuristic)
        tboost = 0.0
        if topic and e.get("specialty"):
            if topic.lower() in e["specialty"].lower():
                tboost = 0.4
        score += tboost

        # distance (closer => higher). If no location provided, give neutral distance score 0.2
        distance_km = None
        if location and "lat" in location and "lon" in location and e.get("lat") is not None:
            try:
                distance_km = _haversine_km(float(location["lat"]), float(location["lon"]), float(e["lat"]), float(e["lon"]))
                if distance_km <= radius_km:
                    # normalized: 1.0 at 0km -> 0.0 at radius_km
                    ds = max(0.0, 1.0 - (distance_km / float(radius_km)))
                    score += 0.4 * ds
                else:
                    # outside radius get small decayed score
                    score += 0.05
            except Exception:
                score += 0.05
        else:
            score += 0.2

        # embedding similarity (if both available)
        emb_score = 0.0
        e_emb = e.get("embedding")
        if embedding is not None and e_emb is not None:
            try:
                emb_score = 0.2 * _cosine_sim(embedding, np.asarray(e_emb))
                score += emb_score
            except Exception:
                pass

        out_item = dict(e)
        out_item["score"] = float(score)
        if distance_km is not None:
            out_item["distance_km"] = float(distance_km)
        out.append(out_item)

    # sort by score desc then distance asc
    out.sort(key=lambda x: (-x.get("score", 0.0), x.get("distance_km", float("inf"))))
    return out[:top_k]

# ---- main public function ----
def run_full_risk_pipeline(questionnaire: dict, parent_concern: str, location: dict = None) -> dict:
    """
    Orchestrates numeric, text, fusion models + sentiment + topic + urgency + expert matching.
    """
    result = {
        "question_order": None,
        "mapped_keys": None,
        "numeric": {},
        "text": {},
        "fusion": {},
        "sentiment": None,
        "embedding": None,
        "embedding_source": None,
        "topic": None,
        "urgency": None,
        "recommended_experts": []
    }

    # 1) align numeric
    numeric_arr, order, mapped = _align_numeric(questionnaire or {})
    result["question_order"] = order
    result["mapped_keys"] = mapped
    numeric_norm = (numeric_arr / 4.0) if numeric_arr.size else np.array([])

    # 2) numeric inference
    if NUMERIC_MODEL is not None and numeric_norm.size:
        try:
            if hasattr(NUMERIC_MODEL, "predict_proba"):
                probs = NUMERIC_MODEL.predict_proba(numeric_norm.reshape(1, -1))
                result["numeric"]["proba"] = np.array(probs).tolist()
                result["numeric"]["pred_class"] = int(np.argmax(probs, axis=1)[0])
            else:
                result["numeric"]["score"] = float(NUMERIC_MODEL.predict(numeric_norm.reshape(1, -1))[0])
        except Exception as e:
            result["numeric"]["error"] = str(e)
            result["numeric"]["expected_n_features"] = getattr(NUMERIC_MODEL, "n_features_in_", None)
            result["numeric"]["provided_n"] = int(numeric_norm.size)

    # 3) sentiment & embedding
    sentiment = _simple_sentiment(parent_concern)
    result["sentiment"] = sentiment

    emb = embed_text(parent_concern)
    result["embedding"] = None if emb["embedding"] is None else list(map(float, np.asarray(emb["embedding"]).reshape(-1)))
    result["embedding_source"] = emb["source"]

    # 4) text model (classification)
    if TEXT_MODEL is not None:
        try:
            if hasattr(TEXT_MODEL, "predict_proba"):
                tp = TEXT_MODEL.predict_proba([parent_concern])
                result["text"]["proba"] = np.array(tp).tolist()
                result["text"]["pred_class"] = int(np.argmax(tp, axis=1)[0])
            else:
                result["text"]["pred"] = TEXT_MODEL.predict([parent_concern])[0]
        except Exception as e:
            result["text"]["error"] = str(e)

    # 5) fusion model: try to assemble numeric + text feature vector
    if FUSION_MODEL is not None:
        try:
            # obtain text feature vector (prefer tfidf saved embedding)
            text_feat = None
            if emb["source"] in ("tfidf", "model_transform"):
                try:
                    text_feat = np.asarray(emb["embedding"]).reshape(1, -1)
                except Exception:
                    text_feat = None
            else:
                # attempt transform from TEXT_MODEL if it exposes a vectorizer step
                if TEXT_MODEL is not None and hasattr(TEXT_MODEL, "transform"):
                    try:
                        out = TEXT_MODEL.transform([parent_concern])
                        try:
                            text_feat = np.asarray(out.toarray()).reshape(1, -1)
                        except Exception:
                            text_feat = np.asarray(out).reshape(1, -1)
                    except Exception:
                        text_feat = None

            expected = getattr(FUSION_MODEL, "n_features_in_", None)
            # if text_feat missing, try to pad zeros to reach expected size
            if text_feat is None:
                num_len = numeric_norm.size
                if expected is not None and expected > num_len:
                    text_len = expected - num_len
                    text_feat = np.zeros((1, max(1, int(text_len))))
                else:
                    text_feat = np.zeros((1, 0)) if num_len else np.zeros((1, 1))

            fusion_input = None
            if numeric_norm.size:
                fusion_input = np.hstack([numeric_norm.reshape(1, -1), text_feat])
            else:
                fusion_input = text_feat

            # ensure shape matches expected if known (if mismatch, trim or pad)
            if expected is not None:
                cur = fusion_input.shape[1]
                if cur < expected:
                    pad = np.zeros((1, expected - cur))
                    fusion_input = np.hstack([fusion_input, pad])
                elif cur > expected:
                    fusion_input = fusion_input[:, :expected]

            result["fusion"]["provided_shape"] = list(fusion_input.shape)
            result["fusion"]["expected_n_features"] = expected

            if hasattr(FUSION_MODEL, "predict_proba"):
                fprobs = FUSION_MODEL.predict_proba(fusion_input)
                result["fusion"]["proba"] = np.array(fprobs).tolist()
                result["fusion"]["pred_class"] = int(np.argmax(fprobs, axis=1)[0])
            else:
                result["fusion"]["score"] = float(FUSION_MODEL.predict(fusion_input)[0])
        except Exception as e:
            result["fusion"]["error"] = str(e)
            result["fusion"]["expected_n_features"] = getattr(FUSION_MODEL, "n_features_in_", None)
            result["fusion"]["provided_shape"] = fusion_input.shape if 'fusion_input' in locals() else None

    # 6) topic extraction (keyword -> mapped label or fallback)
    topic_map = {
        "reading": "Reading Fluency",
        "spell": "Spelling",
        "write": "Writing Coherence",
        "memory": "Working Memory",
        "letters": "Letter/Word Discrimination"
    }
    lowtxt = (parent_concern or "").lower()
    assigned_topic = next((t for kw, t in topic_map.items() if kw in lowtxt), None)
    if not assigned_topic:
        # fallback to text pred class mapping
        if result.get("text", {}).get("pred_class") is not None:
            idx = int(result["text"]["pred_class"])
            idx_map = {0: "General Concern", 1: "Behavioral", 2: "Reading Fluency"}
            assigned_topic = idx_map.get(idx, "General Concern")
        else:
            assigned_topic = "General Concern"
    result["topic"] = assigned_topic

    # 7) urgency
    urgent_keywords = {"strug","cannot","can't","worried","frustrat","panic","cry","refuse","avoid"}
    kw_count = sum(1 for t in urgent_keywords if t in lowtxt)
    kw_score = min(1.0, kw_count / 3.0)
    numeric_high_proba = None
    try:
        if result.get("numeric", {}).get("proba"):
            numeric_high_proba = float(result["numeric"]["proba"][0][-1])
    except Exception:
        numeric_high_proba = None
    sentiment_score = result["sentiment"]["score"] if result["sentiment"] else 0.0
    result["urgency"] = _compute_urgency(numeric_proba=numeric_high_proba, sentiment_score=sentiment_score, keywords_score=kw_score)

    # 8) expert matching
    experts = _load_experts()
    emb_vec = None
    if emb["embedding"] is not None:
        try:
            emb_vec = np.asarray(emb["embedding"]).reshape(-1)
        except Exception:
            emb_vec = None

    matched = match_experts(experts, embedding=emb_vec, topic=assigned_topic, location=location, radius_km=50.0, top_k=5)
    result["recommended_experts"] = matched

    return result
