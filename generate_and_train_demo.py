"""
Synthetic dataset generator + demo training pipeline for Dyscover review demo.

Outputs (when run):
  ./synthetic_outputs/dest2_synthetic.csv
  ./synthetic_outputs/bangor_synthetic.csv
  ./synthetic_outputs/cldq_synthetic.csv
  ./synthetic_outputs/combined_dataset.csv
  ./synthetic_outputs/numeric_model.joblib
  ./synthetic_outputs/text_model.joblib
  ./synthetic_outputs/fusion_model.joblib
  ./synthetic_outputs/run_summary.json

How to swap to XGBoost or transformers:
 - Replace GradientBoostingClassifier with xgboost.XGBClassifier (if you want XGBoost).
 - Replace TF-IDF + TruncatedSVD text pipeline with transformer embeddings (e.g., sentence-transformers),
   then optionally apply PCA/TruncatedSVD to reduce embedding dimension before fusion.
"""
import os
import random
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.pipeline import make_pipeline
from sklearn.metrics import classification_report, accuracy_score
import joblib
import json

random.seed(42)
np.random.seed(42)

OUTDIR = "./synthetic_outputs"
os.makedirs(OUTDIR, exist_ok=True)

def gen_weights(n):
    w = np.clip(np.random.normal(1.0, 0.2, size=n), 0.5, 1.6)
    return np.round(w, 2)

def weighted_avg_score(weights, scores):
    norm = np.array(scores) / 4.0
    return float(np.dot(weights, norm) / np.sum(weights))

def assign_label(weighted_avg):
    # YOUR SPEC: >=0.70 -> low risk (0), >=0.45 -> moderate (1), else high (2)
    if weighted_avg >= 0.70:
        return 0
    elif weighted_avg >= 0.45:
        return 1
    else:
        return 2

def sample_text_concern(label):
    if label == 0:
        templates = [
            "My child enjoys reading and rarely struggles.",
            "Reading is going well, no major concerns.",
            "Mostly fine; sometimes slow but improving."
        ]
    elif label == 1:
        templates = [
            "My child has trouble with some words and spelling occasionally.",
            "I worry about reading speed and small mistakes.",
            "Some difficulties with sequences and memory during story retell."
        ]
    else:
        templates = [
            "My child avoids reading and struggles a lot with spelling.",
            "They frequently misread words and get frustrated.",
            "Serious trouble with letter-sound correspondence and copying."
        ]
    extras = [
        "Works better with support.", "Teacher noticed issues.", "Seems to confuse letters.",
        "Struggles under time pressure.", "Shows frustration and gives up."
    ]
    return random.choice(templates) + " " + random.choice(extras)

def generate_dest2(n=2000):
    items = ["phon_awareness","letter_naming","auditory_memory","rapid_naming",
             "sound_discrimination","motor_copying","rhyme_detection","visual_memory"]
    weights = gen_weights(len(items))
    rows = []
    for _ in range(n):
        scores = np.random.randint(0,5,size=len(items))  # 0-4 Likert
        wavg = weighted_avg_score(weights, scores)
        label = assign_label(wavg)
        text = sample_text_concern(label)
        row = {f"q_{j+1}": int(scores[j]) for j in range(len(items))}
        row.update({items[j]: int(scores[j]) for j in range(len(items))})
        row["weights_sum"] = float(np.sum(weights))
        row["weighted_avg"] = wavg
        row["risk_label"] = label
        row["text_concern"] = text
        rows.append(row)
    df = pd.DataFrame(rows)
    df["dataset"] = "DEST2"
    df.attrs["weights"] = dict(zip(items, list(weights)))
    return df, items, weights

def generate_bangor(n=3000):
    items = ["sequencing","working_memory","left_right_confusion","digit_span",
             "rapid_naming","phoneme_segmentation","months_forward_backward","word_recall","temporal_order"]
    weights = gen_weights(len(items))
    rows = []
    for _ in range(n):
        tier = np.random.choice(["low","moderate","high"], p=[0.5,0.3,0.2])
        if tier=="low":
            vals = np.random.beta(6,2,size=len(items))
        elif tier=="moderate":
            vals = np.random.beta(4,4,size=len(items))
        else:
            vals = np.random.beta(2,6,size=len(items))
        scores = np.clip((vals * 4).round().astype(int), 0, 4)
        wavg = weighted_avg_score(weights, scores)
        label = assign_label(wavg)
        text = sample_text_concern(label)
        row = {f"q_{j+1}": int(scores[j]) for j in range(len(items))}
        row.update({items[j]: int(scores[j]) for j in range(len(items))})
        row["weights_sum"] = float(np.sum(weights))
        row["weighted_avg"] = wavg
        row["risk_label"] = label
        row["text_concern"] = text
        rows.append(row)
    df = pd.DataFrame(rows)
    df["dataset"] = "Bangor"
    df.attrs["weights"] = dict(zip(items, list(weights)))
    return df, items, weights

def generate_cldq(n=2000):
    items = ["reading_fluency","spelling_accuracy","comprehension","word_recognition",
             "syntax","vocabulary","writing_coherence","punctuation","attention_academics"]
    weights = gen_weights(len(items))
    rows = []
    for _ in range(n):
        base = np.random.beta(3,3,size=len(items))
        scores = np.clip((base * 4).round().astype(int), 0, 4)
        scores[0] = min(4, scores[0] + np.random.choice([0,0,1]))
        wavg = weighted_avg_score(weights, scores)
        label = assign_label(wavg)
        text = sample_text_concern(label)
        row = {f"q_{j+1}": int(scores[j]) for j in range(len(items))}
        row.update({items[j]: int(scores[j]) for j in range(len(items))})
        row["weights_sum"] = float(np.sum(weights))
        row["weighted_avg"] = wavg
        row["risk_label"] = label
        row["text_concern"] = text
        rows.append(row)
    df = pd.DataFrame(rows)
    df["dataset"] = "CLDQ"
    df.attrs["weights"] = dict(zip(items, list(weights)))
    return df, items, weights

# Generate CSVs
dest2_df, dest2_items, dest2_w = generate_dest2(2000)
bangor_df, bangor_items, bangor_w = generate_bangor(3000)
cldq_df, cldq_items, cldq_w = generate_cldq(2000)

dest2_path = os.path.join(OUTDIR, "dest2_synthetic.csv")
bangor_path = os.path.join(OUTDIR, "bangor_synthetic.csv")
cldq_path = os.path.join(OUTDIR, "cldq_synthetic.csv")

dest2_df.to_csv(dest2_path, index=False)
bangor_df.to_csv(bangor_path, index=False)
cldq_df.to_csv(cldq_path, index=False)

combined = pd.concat([dest2_df, bangor_df, cldq_df], ignore_index=True, sort=False)
combined_path = os.path.join(OUTDIR, "combined_dataset.csv")
combined.to_csv(combined_path, index=False)

# TRAIN DEMO (numeric-only, text-only, fusion)
q_cols = sorted([c for c in combined.columns if c.startswith("q_")])
X_num = combined[q_cols].fillna(0).astype(int)
y = combined["risk_label"].astype(int)

# numeric-only
Xn_train, Xn_test, y_train, y_test = train_test_split(X_num, y, test_size=0.2, stratify=y, random_state=42)
num_clf = GradientBoostingClassifier(random_state=42)
num_clf.fit(Xn_train, y_train)
y_pred_num = num_clf.predict(Xn_test)
num_acc = accuracy_score(y_test, y_pred_num)

# text-only TFIDF -> SVD -> LogReg
texts = combined["text_concern"].fillna("")
txt_train = texts.loc[Xn_train.index].values
txt_test = texts.loc[Xn_test.index].values
tfidf = TfidfVectorizer(max_features=1000, ngram_range=(1,2))
svd = TruncatedSVD(n_components=64, random_state=42)
txt_pipe = make_pipeline(tfidf, svd, LogisticRegression(max_iter=1000, random_state=42))
txt_pipe.fit(txt_train, y_train)
y_pred_txt = txt_pipe.predict(txt_test)
txt_acc = accuracy_score(y_test, y_pred_txt)

# fusion: numeric + reduced text features
tfidf_all = tfidf.fit_transform(texts)
svd_for_all = TruncatedSVD(n_components=32, random_state=42)
txt_feats_all = svd_for_all.fit_transform(tfidf_all)
X_all_num = X_num.values
X_fusion = np.hstack([X_all_num, txt_feats_all])
Xf_train, Xf_test, yf_train, yf_test = train_test_split(X_fusion, y, test_size=0.2, stratify=y, random_state=42)
fusion_clf = GradientBoostingClassifier(random_state=42)
fusion_clf.fit(Xf_train, yf_train)
y_pred_fusion = fusion_clf.predict(Xf_test)
fusion_acc = accuracy_score(yf_test, y_pred_fusion)

# Save models
joblib.dump(num_clf, os.path.join(OUTDIR, "numeric_model.joblib"))
joblib.dump(txt_pipe, os.path.join(OUTDIR, "text_model.joblib"))
joblib.dump(fusion_clf, os.path.join(OUTDIR, "fusion_model.joblib"))

summary = {
    "dest2_weights": dest2_df.attrs["weights"],
    "bangor_weights": bangor_df.attrs["weights"],
    "cldq_weights": cldq_df.attrs["weights"],
    "numeric_accuracy": float(num_acc),
    "text_accuracy": float(txt_acc),
    "fusion_accuracy": float(fusion_acc),
    "files": {
        "dest2_csv": dest2_path,
        "bangor_csv": bangor_path,
        "cldq_csv": cldq_path,
        "combined_csv": combined_path,
        "models_folder": OUTDIR
    }
}
with open(os.path.join(OUTDIR, "run_summary.json"), "w") as f:
    json.dump(summary, f, indent=2)

print("Done. Results summary:")
print(json.dumps(summary, indent=2))
