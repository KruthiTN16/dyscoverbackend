from django.contrib import admin
from .models import LearnerProfile


@admin.register(LearnerProfile)
class LearnerProfileAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "display_modes",
        "spelling_support",
        "created_at",
    )

    search_fields = ("text_concern",)
    list_filter = ("spelling_support", "created_at")
    ordering = ("-created_at",)

    def display_modes(self, obj):
        return ", ".join(obj.learning_modes) if obj.learning_modes else "—"

    display_modes.short_description = "Learning Modes"
