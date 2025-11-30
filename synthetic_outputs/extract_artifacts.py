# synthetic_outputs/extract_artifacts.py
import os, json, joblib
BASE = os.path.dirname(__file__)  # synthetic_outputs folder
NUM = os.path.join(BASE, "numeric_model.joblib")
TEXT = os.path.join(BASE, "text_model.joblib")
FO = os.path.join(BASE, "feature_order.json")
TV = os.path.join(BASE, "text_vectorizer.joblib")

def safe_get_feature_names(model):
    """
    Return list of feature names if available, else None.
    Handles numpy arrays safely.
    """
    # Try scikit-learn attribute names in order
    for attr in ["feature_names_in_", "feature_names_", "input_features_"]:
        names = getattr(model, attr, None)
        if names is not None:
            try:
                return [str(x) for x in list(names)]
            except Exception:
                pass
    return None

def extract_feature_order():
    print("\n=== Extracting FEATURE ORDER ===")
    if not os.path.exists(NUM):
        print("numeric_model.joblib NOT found.")
        return

    try:
        m = joblib.load(NUM)
    except Exception as e:
        print("Error loading numeric model:", e)
        return

    names = safe_get_feature_names(m)
    if names:
        with open(FO, "w", encoding="utf-8") as fh:
            json.dump(names, fh, indent=2)
        print("✔ Saved feature_order.json with", len(names), "features.")
    else:
        print("✖ Could not find feature names in numeric model.")

def extract_text_vectorizer():
    print("\n=== Extracting TEXT VECTORIZER ===")
    if not os.path.exists(TEXT):
        print("text_model.joblib NOT found.")
        return

    try:
        tm = joblib.load(TEXT)
    except Exception as e:
        print("Error loading text model:", e)
        return

    # If pipeline, locate vectorizer step
    try:
        if hasattr(tm, "named_steps"):
            for name, step in tm.named_steps.items():
                if hasattr(step, "transform"):
                    # Likely vectorizer if it has vocabulary_
                    if hasattr(step, "vocabulary_") or hasattr(step, "get_feature_names_out"):
                        joblib.dump(step, TV)
                        print("✔ Saved text_vectorizer.joblib from pipeline step:", name)
                        return

        # Try tm.steps (another pipeline structure)
        if hasattr(tm, "steps"):
            for name, step in tm.steps:
                if hasattr(step, "transform") and hasattr(step, "vocabulary_"):
                    joblib.dump(step, TV)
                    print("✔ Saved text_vectorizer.joblib from steps:", name)
                    return

        # If text_model IS the vectorizer
        if hasattr(tm, "transform") and hasattr(tm, "vocabulary_"):
            joblib.dump(tm, TV)
            print("✔ Saved text_vectorizer.joblib (model itself).")
            return

        print("✖ Could not locate vectorizer inside text_model.joblib.")
    except Exception as e:
        print("Error extracting vectorizer:", e)

if __name__ == "__main__":
    extract_feature_order()
    extract_text_vectorizer()
