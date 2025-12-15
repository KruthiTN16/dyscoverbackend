import os
import pandas as pd

from django.db import transaction
from ai_tutor.models import LearnerProfile
from ai_tutor.profiling.concern_profiler import detect_profiles


# --------------------------------------------------
# SAFE BASE DIR (works in Django shell + normal run)
# --------------------------------------------------
try:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
except NameError:
    # when executed via exec() in Django shell
    BASE_DIR = os.getcwd()

CSV_PATH = os.path.join(
    BASE_DIR,
    "ai_tutor",
    "synthetic_outputs",
    "combined_dataset.csv"
)

print("🔥 CSV_PATH:", CSV_PATH)
print("📁 Exists?", os.path.exists(CSV_PATH))


@transaction.atomic
def ingest_profiles():
    print("🚀 Starting Learner Profile Ingestion")

    if not os.path.exists(CSV_PATH):
        print("❌ CSV NOT FOUND — stopping")
        return

    df = pd.read_csv(CSV_PATH)

    print(f"📊 Total rows in CSV: {len(df)}")

    if "text_concern" not in df.columns:
        print("❌ text_concern column missing")
        return

    df = df[["text_concern"]].dropna()

    print(f"🧠 Valid concern rows: {len(df)}")

    created = 0

    for concern in df["text_concern"]:
        concern = str(concern).strip()
        if not concern:
            continue

        profiles = detect_profiles(concern)

        modes = []
        if profiles["text"]:
            modes.append("TEXT")
        if profiles["video"]:
            modes.append("VIDEO")
        if profiles["audio"]:
            modes.append("AUDIO")

        LearnerProfile.objects.create(
            text_concern=concern,
            learning_modes=modes,
            spelling_support=profiles["spelling"]
        )

        created += 1

        if created % 500 == 0:
            print(f"✅ Inserted {created} profiles")

    print(f"🎉 DONE — TOTAL PROFILES CREATED: {created}")


# --------------------------------------------------
# ENTRY POINT
# --------------------------------------------------
ingest_profiles()
