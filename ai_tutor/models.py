from django.db import models


class LearnerProfile(models.Model):
    """
    Stores learner profiling derived from parental concern text.
    """

    # Raw parental concern
    text_concern = models.TextField()

    # Example: ["TEXT", "VIDEO"] or ["TEXT", "AUDIO"]
    learning_modes = models.JSONField(
        default=list,
        help_text="Detected learning modes: TEXT, VIDEO, AUDIO"
    )

    # Additional support flags
    spelling_support = models.BooleanField(
        default=False,
        help_text="Whether spelling assistance is required"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        modes = ", ".join(self.learning_modes) if self.learning_modes else "UNSPECIFIED"
        return f"LearnerProfile #{self.id} ({modes})"
