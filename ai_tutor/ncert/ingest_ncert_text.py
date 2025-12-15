# ai_tutor/ncert/ingest_ncert_text.py

import os
from django.conf import settings

from ai_tutor.ncert.lesson_map import NCERT_CLASS_7_SCIENCE
from ai_tutor.ncert.pdf_loader import NCERTPDFLoader


NCERT_PDF_DIR = os.path.join(
    settings.BASE_DIR,
    "ai_tutor",
    "ncert",
    "class_7"
)


def ingest_ncert_pdfs():
    print("🚀 Starting NCERT PDF ingestion (TEXT ONLY)\n")

    for pdf_file, meta in NCERT_CLASS_7_SCIENCE.items():
        pdf_path = os.path.join(NCERT_PDF_DIR, pdf_file)

        print(f"📘 Processing: {pdf_file}")
        print(f"   → Chapter {meta['chapter']}: {meta['chapter_name']}")

        loader = NCERTPDFLoader(pdf_path)
        text = loader.extract_text()

        print(f"   → Extracted characters: {len(text)}")
        print(f"   → Sample preview:\n{text[:500]}")
        print("-" * 80)

    print("✅ NCERT TEXT INGESTION COMPLETE")


def run():
    ingest_ncert_pdfs()


run()
