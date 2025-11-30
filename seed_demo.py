# scripts/seed_demo.py
import random
import json
from datetime import datetime, timedelta
from django.contrib.auth import get_user_model
from django.db import transaction

# models (adjust import if you placed models elsewhere)
from assessments.models import Questionnaire, Assessment, RiskResult, ConcernAnalysis

User = get_user_model()

# ---------- small helpers ----------
def simple_sentiment_label(text: str):
    if not text or not text.strip():
        return {"label": "neutral", "score": 0.0}
    neg_tokens = {"not","no","cant","cannot","never","hard","difficult","strug","frustrat","avoid","panic","cry"}
    t = text.lower()
    neg_count = sum(1 for w in neg_tokens if w in t)
    # simple score: fraction of negative keywords (bounded)
    score = min(1.0, neg_count / 3.0)
    label = "negative" if score > 0 else "positive"
    return {"label": label, "score": float(score)}

def weighted_avg_from_answers(answers: dict, weights: list):
    # answers: dict of canonical q_1..q_9 ints 0-4
    vals = []
    for w in weights:
        key = w["key"]
        vals.append(float(answers.get(key, 0)) / 4.0)
    weights_vals = [w["weight"] for w in weights]
    if sum(weights_vals) == 0:
        return 0.0
    return float(sum(v * wt for v, wt in zip(vals, weights_vals)) / sum(weights_vals))

def risk_label_from_score(weighted_avg: float):
    # same thresholds you defined (note: weighted_avg in 0..1)
    if weighted_avg >= 0.70:
        return "low"
    elif weighted_avg >= 0.45:
        return "moderate"
    else:
        return "high"

# ---------- canonical weights used to compute risk (example) ----------
# keep keys q_1..q_9 so alignment matches your feature_order artifact if needed
DEFAULT_WEIGHTS_BANGOR = [
    {"key":"q_1","weight":0.96}, {"key":"q_2","weight":0.60}, {"key":"q_3","weight":0.68},
    {"key":"q_4","weight":1.14}, {"key":"q_5","weight":0.67}, {"key":"q_6","weight":1.15},
    {"key":"q_7","weight":1.02}, {"key":"q_8","weight":0.97}, {"key":"q_9","weight":0.98}
]

# ---------- demo data generators ----------
first_names = ["Arjun","Meera","Asha","Ravi","Ananya","Karan","Pooja","Sahil","Maya","Ishaan","Neha","Rohit","Divya","Aditya","Tanya"]
last_names = ["Shah","Gupta","Iyer","Khan","Rao","Singh","Patel","Nair","Bose","Desai"]

sample_concerns = [
    "My child avoids reading aloud, confuses letters and gets frustrated quickly.",
    "Has difficulty remembering sequences in stories and instructions. Spells common words wrong.",
    "Slow reading compared to classmates and avoids writing tasks.",
    "Struggles to break words into syllables and has poor rapid naming recall.",
    "Confuses left and right and mixes up similar letters when writing."
]

@transaction.atomic
def run(seed_parents=50, n_assessments=200):
    print("Seeding demo data...")

    # 1) create questionnaires if not present
    questionnaires = {}
    q_specs = [
        ("DEST-2 (4-6)", "dest2"),
        ("Bangor (7-11)", "bangor"),
        ("CLDQ (12+)", "cldq")
    ]
    for title, slug in q_specs:
        qobj, created = Questionnaire.objects.get_or_create(slug=slug, defaults={"title": title})
        questionnaires[slug] = qobj
        if created:
            print("Created questionnaire:", title)

    # 2) ensure a pool of parent users exists
    parents = list(User.objects.filter(is_staff=False, is_superuser=False)[:seed_parents])
    needed = seed_parents - len(parents)
    for i in range(needed):
        fn = random.choice(first_names)
        ln = random.choice(last_names)
        # attempt many reasonable username/email combinations
        uname = f"{fn.lower()}.{ln.lower()}{random.randint(1,999)}"
        email = f"{uname}@example.com"
        try:
            # try common create_user API (email + password)
            u = User.objects.create_user(email=email, password="Passw0rd!", first_name=fn, last_name=ln)
        except TypeError:
            # fallback if create_user signature different
            u = User.objects.create(username=uname, email=email)
            try:
                u.set_password("Passw0rd!"); u.save()
            except Exception:
                pass
        parents.append(u)
    print(f"Using {len(parents)} parent users for seeding.")

    # 3) create assessments
    created_assessments = 0
    for i in range(n_assessments):
        parent = random.choice(parents)
        student_name = f"{random.choice(first_names)} {random.choice(last_names)}"
        questionnaire = random.choice(list(questionnaires.values()))

        # create answers dict based on questionnaire choice length:
        # DEST-2 -> 8 items (q_1..q_8), Bangor/CLDQ -> 9 items
        if questionnaire.slug == "dest2":
            q_keys = [f"q_{j}" for j in range(1,9)]
        else:
            q_keys = [f"q_{j}" for j in range(1,10)]

        # sample answers biased by risk tier (some randomness)
        answers = {}
        for k in q_keys:
            # sample 0..4 with slight bias towards sometimes higher
            answers[k] = random.choices([0,1,2,3,4], weights=[5,10,25,35,25])[0]

        asst = Assessment.objects.create(
            parent=parent,
            student_name=student_name,
            questionnaire=questionnaire,
            answers=answers
        )

        # compute weighted avg for bangor/cldq using DEFAULT_WEIGHTS_BANGOR if 9 items,
        # otherwise use simple uniform weights
        if len(q_keys) == 9:
            wavg = weighted_avg_from_answers(answers, DEFAULT_WEIGHTS_BANGOR)
        else:
            # uniform weights for 8 items
            weights = [{"key":k,"weight":1.0} for k in q_keys]
            wavg = weighted_avg_from_answers(answers, weights)

        r_label = risk_label_from_score(wavg)
        rscore = float(wavg)

        RiskResult.objects.create(
            assessment=asst,
            risk_score=rscore,
            risk_level=r_label,
            method="synthetic_demo_v1"
        )

        # simple concern analysis
        concern_text = random.choice(sample_concerns)
        sent = simple_sentiment_label(concern_text)
        analysis = {
            "text": concern_text,
            "keywords": [kw for kw in ["reading","spelling","memory","letters","avoid"] if kw in concern_text.lower()],
            "sentiment": sent
        }
        ConcernAnalysis.objects.create(
            assessment=asst,
            analysis=analysis,
            sentiment_label=sent["label"],
            sentiment_score=sent["score"]
        )

        created_assessments += 1

    print(f"Created: {len(questionnaires)} questionnaires, {len(parents)} parents, {created_assessments} assessments.")
    print("Done.")
# ---------- run ----------
if __name__ == "__main__":
    run()
