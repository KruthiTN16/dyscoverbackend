"""
Learning Path Decision Engine

Converts LearnerProfile → Learning Path Configuration
NO execution, only decisions.
"""

from ai_tutor.learning_path.mode_handlers import (
    enable_text_mode,
    enable_video_mode,
    enable_audio_mode,
    enable_spelling_support,
)


def decide_learning_path(learner_profile):
    """
    Main decision engine.

    Input:
        learner_profile (LearnerProfile model instance)

    Output:
        dict describing enabled learning modes & features
    """

    learning_modes = learner_profile.learning_modes or []

    path_config = {
        "modes": [],
        "features": {
            "chatbot": True,   # chatbot is ALWAYS available
            "spelling_support": False,
        },
        "sources": []
    }

    # -----------------------------
    # TEXT MODE
    # -----------------------------
    if "TEXT" in learning_modes:
        path_config["modes"].append("TEXT")
        path_config["sources"].append(
            enable_text_mode()
        )

    # -----------------------------
    # VIDEO MODE
    # -----------------------------
    if "VIDEO" in learning_modes:
        path_config["modes"].append("VIDEO")
        path_config["sources"].append(
            enable_video_mode()
        )

    # -----------------------------
    # AUDIO MODE
    # -----------------------------
    if "AUDIO" in learning_modes:
        path_config["modes"].append("AUDIO")
        path_config["sources"].append(
            enable_audio_mode()
        )

    # -----------------------------
    # SPELLING SUPPORT (ADD-ON)
    # -----------------------------
    if learner_profile.spelling_support:
        path_config["features"]["spelling_support"] = True
        path_config["features"].update(
            enable_spelling_support()
        )

    return path_config
