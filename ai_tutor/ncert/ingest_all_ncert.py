# ai_tutor/ncert/ingest_all_ncert.py

import os
from django.conf import settings

from ai_tutor.ncert.pdf_loader import NCERTPDFLoader
from ai_tutor.ncert.text_chunker import chunk_ncert_text
from ai_tutor.ncert.lesson_map import NCERT_CLASS_7_SCIENCE
from ai_tutor.embeddings.minilm import MiniLMEmbedder
from ai_tutor.vectorstore.chroma_store import NCERTVectorStore


# --------------------------------------------------
# NCERT PDF DIRECTORY
# --------------------------------------------------
PDF_DIR = os.path.join(
    settings.BASE_DIR,
    "ai_tutor",
    "ncert",
    "class_7"
)


def ingest_all():
    print("\n🚀 Starting NCERT Class 7 ingestion")
    print(f"📁 PDF directory: {PDF_DIR}")

    if not os.path.exists(PDF_DIR):
        print("❌ PDF directory does NOT exist")
        return

    embedder = MiniLMEmbedder()
    store = NCERTVectorStore()

    total_chunks = 0
    processed = 0
    skipped = 0

    for pdf_name, meta in NCERT_CLASS_7_SCIENCE.items():
        pdf_path = os.path.join(PDF_DIR, pdf_name)

        print(f"\n🔍 Looking for: {pdf_path}")

        if not os.path.exists(pdf_path):
            print(f"❌ MISSING PDF: {pdf_name}")
            skipped += 1
            continue

        print(f"📘 Processing {pdf_name} — Chapter {meta['chapter']}: {meta['chapter_name']}")

        # -----------------------------
        # 1. Extract text
        # -----------------------------
        text = NCERTPDFLoader(pdf_path).extract_text()

        if not text or len(text.strip()) < 500:
            print("⚠️ Very little text extracted — skipping")
            skipped += 1
            continue

        print(f"📄 Extracted characters: {len(text)}")

        # -----------------------------
        # 2. Chunk text
        # -----------------------------
        chunks = chunk_ncert_text(text, meta)

        if not chunks:
            print("⚠️ No chunks created — skipping")
            skipped += 1
            continue

        print(f"✂️ Chunks created: {len(chunks)}")

        # -----------------------------
        # 3. Embed
        # -----------------------------
        embeddings = embedder.embed_texts(
            [c["content"] for c in chunks]
        )

        # -----------------------------
        # 4. Store
        # -----------------------------
        store.add_chunks(chunks, embeddings)

        total_chunks += len(chunks)
        processed += 1

    print("\n🎉 NCERT INGESTION COMPLETE")
    print(f"✅ Chapters processed: {processed}")
    print(f"⚠️ Chapters skipped: {skipped}")
    print(f"📦 Total chunks stored: {total_chunks}")
    print(f"🧠 Vector DB count now: {store.count()}")


# --------------------------------------------------
# ENTRY POINT
# --------------------------------------------------
def run():
    ingest_all()


run()
