import os
import json
import random
import pandas as pd

from django.contrib.auth import get_user_model
from django.db import transaction

from assessments.models import (
    Assessment,
    Questionnaire,
    ConcernAnalysis,
    RiskResult
)

# Optional expert ingestion
try:
    from specialists.models import Expert
except Exception:
    Expert = None


# --------------------------------------------------
# CONFIG
# --------------------------------------------------
BASE_DIR = os.getcwd()
DATA_DIR = os.path.join(BASE_DIR, "synthetic_outputs")
User = get_user_model()


# --------------------------------------------------
# HELPERS
# --------------------------------------------------
def get_or_create_parent(idx):
    username = f"synthetic_parent_{idx}"
    user, created = User.objects.get_or_create(username=username)
    if created:
        user.set_password("demo123")
        user.save()
    return user


def ensure_questionnaire():
    q, _ = Questionnaire.objects.get_or_create(
        slug="dyscover-master",
        defaults={"title": "Dyscover Master Questionnaire"}
    )
    return q


def extract_answers(row):
    return {
        col: int(row[col])
        for col in row.index
        if col.startswith("q_") and pd.notna(row[col])
    }


# --------------------------------------------------
# INGEST CSV → ASSESSMENTS
# --------------------------------------------------
@transaction.atomic
def ingest_csv_data():
    questionnaire = ensure_questionnaire()
    assessment_count = 0

    for file in os.listdir(DATA_DIR):
        if not file.endswith(".csv"):
            continue

        print(f"📥 Processing CSV: {file}")
        df = pd.read_csv(os.path.join(DATA_DIR, file))

        for idx, row in df.iterrows():
            parent = get_or_create_parent(idx)
            answers = extract_answers(row)

            assessment = Assessment.objects.create(
                parent=parent,
                student_name=f"{file.replace('.csv','')}_student_{idx}",
                questionnaire=questionnaire,
                answers=answers
            )
            assessment_count += 1

            # Concern analysis (schema-correct)
            ConcernAnalysis.objects.create(
                assessment=assessment,
                sentiment_label="negative"
            )

            # Risk result
            RiskResult.objects.create(
                assessment=assessment,
                risk_level=row.get( 
                    "risk_level", 
                    random.choice(["Low", "Medium", "High"])
                ),
                method="Synthetic Dataset"
            )


    print("✅ CSV INGEST COMPLETE")
    print("Assessments created:", assessment_count)


# --------------------------------------------------
# INGEST EXPERTS
# --------------------------------------------------
@transaction.atomic
def ingest_experts():
    if Expert is None:
        print("⚠️ No Expert model found. Skipping experts.")
        return

    file = os.path.join(DATA_DIR, "experts_demo_with_embeddings.json")
    if not os.path.exists(file):
        print("⚠️ Expert JSON not found.")
        return

    with open(file, "r", encoding="utf-8") as f:
        experts = json.load(f)

    created = 0
    for e in experts:
        _, was_created = Expert.objects.get_or_create(
            name=e.get("name"),
            defaults={
                "specialties": ", ".join(e.get("specialties", [])),
                "tags": ", ".join(e.get("tags", [])),
                "latitude": e.get("lat"),
                "longitude": e.get("lon"),
                "bio": e.get("bio", ""),
                "rating": e.get("rating"),
                "reviews": e.get("reviews"),
                "languages": ", ".join(e.get("languages", [])),
                "availability": e.get("availability"),
                "email": e.get("contact", {}).get("email"),
                "phone": e.get("contact", {}).get("phone", ""),
            }
        )
        if was_created:
            created += 1

    print("✅ Experts ingested:", created)


# --------------------------------------------------
# RUN
# --------------------------------------------------
def run():
    print("🚀 STARTING MASTER INGESTION")
    ingest_csv_data()
    ingest_experts()
    print("🎉 ALL DATA INGESTED SUCCESSFULLY")


run()
