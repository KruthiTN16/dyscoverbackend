from ai_tutor.youtube.transcript_loader import YouTubeTranscriptLoader
from ai_tutor.ncert.text_chunker import chunk_ncert_text
from ai_tutor.embeddings.minilm import MiniLMEmbedder
from ai_tutor.vectorstore.youtube_chroma_store import YTVectorStore


def ingest_youtube_video(video_id: str, chapter: int, chapter_name: str):
    print(f"🎥 Checking captions for video: {video_id}")

    try:
        text = YouTubeTranscriptLoader(video_id).load()
    except RuntimeError as e:
        print(f"❌ Skipped: {e}")
        return False

    print(f"📄 Transcript length: {len(text)}")

    metadata = {
        "source": "YOUTUBE",
        "video_id": video_id,
        "chapter": chapter,
        "chapter_name": chapter_name
    }

    chunks = chunk_ncert_text(text, metadata)
    print(f"✂️ Chunks created: {len(chunks)}")

    embedder = MiniLMEmbedder()
    embeddings = embedder.embed_texts(
        [c["content"] for c in chunks]
    )

    store = YTVectorStore()
    store.add_chunks(chunks, embeddings)

    print("✅ YouTube video ingested (captions-based)")
    return True
