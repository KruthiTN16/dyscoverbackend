# ml_inference/services/expert_matcher.py
import math
import numpy as np
from typing import List, Dict, Optional

def _cosine(u: np.ndarray, v: np.ndarray) -> float:
    try:
        if u is None or v is None:
            return 0.0
        u = np.asarray(u, dtype=float)
        v = np.asarray(v, dtype=float)
        if u.size == 0 or v.size == 0:
            return 0.0
        num = float(np.dot(u, v))
        den = float(np.linalg.norm(u) * np.linalg.norm(v))
        return 0.0 if den == 0 else max(min(num / den, 1.0), -1.0)
    except Exception:
        return 0.0

def _haversine_km(lat1, lon1, lat2, lon2):
    # returns distance in km
    R = 6371.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2.0)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

def match_experts(
    experts: List[Dict],
    embedding: Optional[np.ndarray],
    topic: Optional[str] = None,
    location: Optional[Dict] = None,
    radius_km: float = 50.0,
    top_k: int = 5
) -> List[Dict]:
    """
    experts: list of dicts with fields:
      - id, name, specialties (list or csv string), topics (list), lat, lon, rating (optional)
    embedding: numpy vector or None
    topic: string (e.g., "Reading Fluency")
    location: {"lat": float, "lon": float} optional
    """

    scored = []
    for e in experts:
        # topic filter (if provided, prefer experts that list the topic)
        e_topics = e.get("topics") or []
        topic_score = 1.0 if not topic else (1.0 if topic in e_topics or any(topic.lower() in t.lower() for t in e_topics) else 0.6)

        # semantic similarity (embedding)
        sem = _cosine(np.asarray(embedding) if embedding is not None else np.array([]), np.asarray(e.get("embedding") or []))
        # if expert has no stored embedding, semantic similarity is lowered
        if (e.get("embedding") is None) or (isinstance(e.get("embedding"), (list,tuple)) and len(e.get("embedding"))==0):
            sem = sem * 0.6

        # geo distance
        dist_km = None
        geo_score = 1.0
        if location and ("lat" in e) and ("lon" in e):
            try:
                dist_km = _haversine_km(location["lat"], location["lon"], float(e["lat"]), float(e["lon"]))
                # score decays with distance; inside radius -> 1, at 2*radius -> 0.5 etc.
                geo_score = max(0.0, 1.0 - (dist_km / (radius_km * 2)))
            except Exception:
                dist_km = None
                geo_score = 0.6

        # combine: weighted: semantic 50%, topic 20%, geo 30% (tunable)
        combined = (0.5 * (0.5 + 0.5*sem)) + (0.2 * topic_score) + (0.3 * geo_score)
        scored.append({
            "expert": e,
            "similarity": float(sem),
            "topic_score": float(topic_score),
            "distance_km": float(dist_km) if dist_km is not None else None,
            "geo_score": float(geo_score),
            "combined_score": float(combined)
        })

    # sort descending by combined_score
    scored_sorted = sorted(scored, key=lambda x: x["combined_score"], reverse=True)
    top = scored_sorted[:top_k]
    # format output
    out = []
    for s in top:
        e = s["expert"].copy()
        e.update({
            "similarity": s["similarity"],
            "distance_km": s["distance_km"],
            "combined_score": s["combined_score"]
        })
        out.append(e)
    return out
