# ai_tutor/youtube/context_guard.py

def is_out_of_context(chunks, question=None):
    """
    YouTube guard:
    - Block ONLY if content is clearly unrelated
    - Allow partial / inferred answers
    """

    if not chunks:
        return True  # nothing retrieved at all

    distances = [float(c["distance"]) for c in chunks]
    min_distance = min(distances)

    # MUCH more relaxed threshold
    DISTANCE_THRESHOLD = 2.2

    # If ANY chunk is reasonably close → allow
    if min_distance <= DISTANCE_THRESHOLD:
        return False

    return True
