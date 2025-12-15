def is_out_of_context(chunks, question=None):
    """
    Returns True if question is OUTSIDE syllabus
    Returns False if question IS relevant
    """

    if not chunks:
        return True  # nothing retrieved → out of syllabus

    # 1️⃣ Semantic distance check
    distances = [float(c["distance"]) for c in chunks]
    min_distance = min(distances)

    # 2️⃣ Chapter consistency check
    chapter_names = {
        c["metadata"].get("chapter_name", "").lower()
        for c in chunks
    }

    # ---- TUNABLE THRESHOLDS ----
    DISTANCE_THRESHOLD = 1.2   # 🔥 RELAXED (was too strict)
    MIN_CHUNKS_REQUIRED = 2

    # ---- LOGIC ----
    if min_distance <= DISTANCE_THRESHOLD:
        return False  # ✅ relevant

    if len(chunks) >= MIN_CHUNKS_REQUIRED and len(chapter_names) == 1:
        # All chunks point to same NCERT chapter → allow
        return False

    return True
