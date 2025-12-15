import json, math, os
import numpy as np
from typing import List, Dict

BASE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "synthetic_outputs")
EXPERTS_FILE = os.path.join(BASE, "experts_demo_with_embeddings.json")

# --- helpers ---
def _cosine_sim(a: np.ndarray, b: np.ndarray) -> float:
    if a is None or b is None: return 0.0
    na = np.linalg.norm(a); nb = np.linalg.norm(b)
    if na == 0 or nb == 0: return 0.0
    return float(np.dot(a, b) / (na * nb))

def _haversine_km(lat1, lon1, lat2, lon2):
    # returns distance in kilometers
    R = 6371.0
    phi1 = math.radians(lat1); phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1); dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

def load_experts() -> List[Dict]:
    if not os.path.exists(EXPERTS_FILE):
        return []
    with open(EXPERTS_FILE, "r", encoding="utf-8") as fh:
        return json.load(fh)

def _normalize_rating(rating: float) -> float:
    # map 1..5 -> 0..1
    return max(0.0, min(1.0, (rating - 1.0) / 4.0))

def match_experts(
    experts: List[Dict],
    embedding: List[float] = None,
    topic: str = None,
    location: Dict = None,
    radius_km: float = 50.0,
    top_k: int = 5
) -> List[Dict]:
    """
    Returns top_k matched experts with combined score and reasoning.
    :param experts: loaded experts list (from JSON)
    :param embedding: 1D list or np.array for user concern semantic vector (or None)
    :param topic: string topic e.g. "Reading Fluency"
    :param location: {"lat": float, "lon": float} or None
    :param radius_km: radius for proximity scoring
    """
    emb_vec = None if embedding is None else np.asarray(embedding, dtype=float).reshape(-1)
    scored = []
    for ex in experts:
        ex_emb = ex.get("embedding")
        ex_vec = None if ex_emb is None else np.asarray(ex_emb, dtype=float).reshape(-1)
        # semantic score
        sem = _cosine_sim(emb_vec, ex_vec) if emb_vec is not None and ex_vec is not None else 0.0
        sem = max(0.0, (sem + 1.0) / 2.0)  # map -1..1 -> 0..1

        # topic match boost
        topic_boost = 0.0
        if topic:
            low = topic.lower()
            # check specialties + tags for topic keywords
            for s in ex.get("specialties", []):
                if low in s.lower():
                    topic_boost = max(topic_boost, 0.35)
            for t in ex.get("tags", []):
                if low in t.lower():
                    topic_boost = max(topic_boost, 0.25)

        # proximity
        distance_km = None
        proximity_score = 0.0
        if location and ex.get("lat") is not None and ex.get("lon") is not None:
            distance_km = _haversine_km(location["lat"], location["lon"], ex["lat"], ex["lon"])
            proximity_score = max(0.0, 1.0 - (distance_km / float(radius_km)))  # 1 at 0km, 0 at radius_km+

        # rating normalized
        rating_score = _normalize_rating(ex.get("rating", 3.0))

        # combined score (tunable weights)
        combined = (
            0.55 * sem +          # semantic similarity heavy
            0.20 * rating_score + # prefer higher rated
            0.15 * proximity_score + 
            0.10 * topic_boost
        )

        scored.append({
            "id": ex["id"],
            "name": ex["name"],
            "specialties": ex.get("specialties", []),
            "bio": ex.get("bio"),
            "rating": ex.get("rating"),
            "reviews": ex.get("reviews"),
            "lat": ex.get("lat"),
            "lon": ex.get("lon"),
            "distance_km": round(distance_km, 2) if distance_km is not None else None,
            "semantic": round(sem, 4),
            "proximity": round(proximity_score, 4),
            "topic_boost": round(topic_boost, 4),
            "rating_score": round(rating_score, 4),
            "combined_score": float(round(combined, 6))
        })

    # sort and return top_k
    scored_sorted = sorted(scored, key=lambda x: x["combined_score"], reverse=True)
    return scored_sorted[:top_k]
