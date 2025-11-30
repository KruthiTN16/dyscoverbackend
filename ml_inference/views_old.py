# ml_inference/views.py
import os
import joblib
import numpy as np
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from .serializers import AssessmentPredictSerializer

# --- simple sentiment fallback (replace with transformer later) ---
_negative_tokens = {"not","don't","dont","no","never","hard","difficult","struggle","struggles","can't","cant","cannot","frustrat","worri","worried"}
def simple_sentiment(text: str) -> dict:
    t = (text or "").lower()
    if not t.strip():
        return {"sentiment": "neutral", "score": 0.0}
    neg_count = sum(1 for w in _negative_tokens if w in t)
    polarity = -neg_count / max(1, len(t.split()))
    if polarity < -0.02:
        return {"sentiment": "negative", "score": float(polarity)}
    return {"sentiment": "positive", "score": float(-polarity) if polarity>0 else 0.0}

# --- artifact paths (point to your .joblib files) ---
BASE = os.path.join(settings.BASE_DIR, "synthetic_outputs")
NUMERIC_MODEL_FILES = [
    os.path.join(BASE, "numeric_model.joblib"),
    os.path.join(BASE, "numeric_model.joblib"),  # duplicates ok
]
TEXT_MODEL_FILES = [
    os.path.join(BASE, "text_model.joblib"),
    os.path.join(BASE, "text_model.joblib"),
]
FUSION_MODEL_FILES = [
    os.path.join(BASE, "fusion_model.joblib"),
    os.path.join(BASE, "fusion_model.joblib"),
]

# --- load + cache models once at import time (safe for dev) ---
def _try_load(paths):
    for p in paths:
        if os.path.exists(p):
            try:
                return joblib.load(p)
            except Exception:
                # try again with mmap_mode None if joblib artifact different
                return joblib.load(p, mmap_mode=None)
    return None

NUMERIC_MODEL = _try_load(NUMERIC_MODEL_FILES)
TEXT_MODEL = _try_load(TEXT_MODEL_FILES)
FUSION_MODEL = _try_load(FUSION_MODEL_FILES)

class PredictAssessmentView(APIView):
    """
    POST payload:
    {
      "questionnaire": {"q1":3,"q2":2,...},
      "free_text": "My child avoids reading aloud ..."
    }
    """
    def post(self, request):
        ser = AssessmentPredictSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        data = ser.validated_data
        q = data.get("questionnaire", {})
        free_text = data.get("free_text", "")

        keys = sorted(q.keys())
        numeric_vals = np.array([q[k] for k in keys], dtype=float) if keys else np.array([], dtype=float)
        numeric_norm = numeric_vals / 4.0 if numeric_vals.size else np.array([])

        resp = {
            "input_keys": keys,
            "numeric_values": numeric_vals.tolist(),
            "numeric_normalized": numeric_norm.tolist(),
            "models_found": {
                "numeric": bool(NUMERIC_MODEL),
                "text": bool(TEXT_MODEL),
                "fusion": bool(FUSION_MODEL),
            }
        }

        # numeric model inference
        if NUMERIC_MODEL is not None and numeric_norm.size:
            try:
                if hasattr(NUMERIC_MODEL, "predict_proba"):
                    probs = NUMERIC_MODEL.predict_proba(numeric_norm.reshape(1, -1))
                    resp["numeric_proba"] = np.array(probs).tolist()
                    resp["numeric_pred_class"] = int(np.argmax(probs, axis=1)[0])
                else:
                    pred = float(NUMERIC_MODEL.predict(numeric_norm.reshape(1, -1))[0])
                    resp["numeric_score"] = pred
            except Exception as e:
                resp["numeric_error"] = str(e)

        # text sentiment (fallback)
        sentiment = simple_sentiment(free_text)
        resp["text_sentiment"] = sentiment

        # text model inference (if available)
        if TEXT_MODEL is not None:
            try:
                if hasattr(TEXT_MODEL, "predict_proba"):
                    tp = TEXT_MODEL.predict_proba([free_text])
                    resp["text_proba"] = np.array(tp).tolist()
                    resp["text_pred_class"] = int(np.argmax(tp, axis=1)[0])
                else:
                    tp = TEXT_MODEL.predict([free_text])
                    resp["text_pred"] = tp[0]
            except Exception as e:
                resp["text_error"] = str(e)

        # fusion inference
        if FUSION_MODEL is not None:
            try:
                # attempt to build fusion input: numeric norm + text features (if text pipeline has transform)
                if TEXT_MODEL is not None and hasattr(TEXT_MODEL, "transform"):
                    try:
                        text_feat = TEXT_MODEL.transform([free_text])
                        # handle sparse
                        try:
                            text_arr = np.asarray(text_feat.toarray()).reshape(1, -1)
                        except Exception:
                            text_arr = np.asarray(text_feat).reshape(1, -1)
                        fusion_input = np.hstack([numeric_norm.reshape(1, -1), text_arr]) if numeric_norm.size else text_arr
                    except Exception:
                        fusion_input = numeric_norm.reshape(1, -1) if numeric_norm.size else np.zeros((1,1))
                else:
                    fusion_input = numeric_norm.reshape(1, -1) if numeric_norm.size else np.zeros((1,1))

                if hasattr(FUSION_MODEL, "predict_proba"):
                    fprobs = FUSION_MODEL.predict_proba(fusion_input)
                    resp["fusion_proba"] = np.array(fprobs).tolist()
                    resp["fusion_pred_class"] = int(np.argmax(fprobs, axis=1)[0])
                else:
                    fscore = float(FUSION_MODEL.predict(fusion_input)[0])
                    resp["fusion_score"] = fscore
            except Exception as e:
                resp["fusion_error"] = str(e)

        # SHAP explanation for numeric XGBoost-like models
        try:
            import shap
            if NUMERIC_MODEL is not None and (hasattr(NUMERIC_MODEL, "get_booster") or hasattr(NUMERIC_MODEL, "booster_")):
                explainer = shap.TreeExplainer(NUMERIC_MODEL)
                shap_vals = explainer.shap_values(numeric_norm.reshape(1, -1))
                # convert to serializable lists
                if isinstance(shap_vals, list):
                    resp["shap_numeric"] = [np.array(sv).tolist() for sv in shap_vals]
                else:
                    resp["shap_numeric"] = np.array(shap_vals).tolist()
            else:
                if NUMERIC_MODEL is not None and hasattr(NUMERIC_MODEL, "feature_importances_"):
                    resp["feature_importances"] = np.array(NUMERIC_MODEL.feature_importances_).tolist()
        except Exception as e:
            resp["shap_error"] = str(e)

        # placeholder expert recommendations (to be replaced with RAG + geo filter)
        resp["recommended_experts"] = [
            {"id": "expert_1", "name": "Dr. Placeholder", "specialty": "Dyslexia Assessment"},
            {"id": "expert_2", "name": "Tutor Placeholder", "specialty": "Reading Intervention"},
        ]

        return Response(resp, status=status.HTTP_200_OK)
