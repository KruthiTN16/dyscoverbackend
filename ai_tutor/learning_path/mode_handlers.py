"""
Mode Handlers

Each function describes WHAT a learning mode enables.
NO execution logic here.
"""

# --------------------------------------------------
# TEXT MODE
# --------------------------------------------------
def enable_text_mode():
    """
    NCERT textbook based learning
    """
    return {
        "type": "TEXT",
        "source": "NCERT_PDF",
        "features": {
            "long_form_explanations": True,
            "simplified_language": True,
            "structured_notes": True,
            "chatbot_enabled": True,
        },
        "rag": {
            "enabled": True,
            "vector_source": "ncert_chunks"
        }
    }


# --------------------------------------------------
# VIDEO MODE
# --------------------------------------------------
def enable_video_mode():
    """
    YouTube video based learning
    """
    return {
        "type": "VIDEO",
        "source": "YOUTUBE",
        "selection": {
            "top_k": 3,
            "class_level": 7,
            "curriculum_aligned": True
        },
        "features": {
            "video_player": True,
            "pause_and_ask": True,
            "chatbot_enabled": True,
        },
        "rag": {
            "enabled": True,
            "vector_source": "youtube_transcripts"
        }
    }


# --------------------------------------------------
# AUDIO MODE
# --------------------------------------------------
def enable_audio_mode():
    """
    Audio-first learning (derived from videos)
    """
    return {
        "type": "AUDIO",
        "source": "YOUTUBE_AUDIO",
        "features": {
            "audio_only": True,
            "replay_support": True,
            "chatbot_enabled": True,
        },
        "rag": {
            "enabled": True,
            "vector_source": "audio_transcripts"
        }
    }


# --------------------------------------------------
# SPELLING SUPPORT (ADD-ON)
# --------------------------------------------------
def enable_spelling_support():
    """
    Additional spelling assistance
    """
    return {
        "spell_check": True,
        "phonetic_suggestions": True,
        "word_breakdown": True,
        "slow_reading_mode": True
    }
