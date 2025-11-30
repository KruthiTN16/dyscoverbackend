from django.contrib import admin
from django.contrib.admin.sites import NotRegistered
from .models import Assessment, RiskResult, ConcernAnalysis, Questionnaire


# ---- Unregister if needed ----
for model in [Assessment, RiskResult, ConcernAnalysis, Questionnaire]:
    try:
        admin.site.unregister(model)
    except NotRegistered:
        pass


# ---- Questionnaire ----
@admin.register(Questionnaire)
class QuestionnaireAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "slug", "created_at")
    search_fields = ("title", "slug")
    ordering = ("-created_at",)


# ---- Assessment ----
@admin.register(Assessment)
class AssessmentAdmin(admin.ModelAdmin):
    list_display = ("id", "student_name", "get_parent", "questionnaire", "created_at")
    search_fields = ("student_name", "parent__email", "parent__first_name")
    list_filter = ("questionnaire", "created_at")
    ordering = ("-created_at",)

    def get_parent(self, obj):
        return obj.parent
    get_parent.short_description = "Parent"


# ---- RiskResult ----
@admin.register(RiskResult)
class RiskResultAdmin(admin.ModelAdmin):
    list_display = ("id", "assessment", "risk_level", "risk_score", "method", "created_at")
    search_fields = ("assessment__student_name", "risk_level")
    ordering = ("-created_at",)
    list_filter = ("risk_level", "method")


# ---- ConcernAnalysis ----
@admin.register(ConcernAnalysis)
class ConcernAnalysisAdmin(admin.ModelAdmin):
    list_display = ("id", "assessment", "sentiment_label", "sentiment_score", "created_at")
    search_fields = ("assessment__student_name", "sentiment_label")
    list_filter = ("sentiment_label", "created_at")
    ordering = ("-created_at",)
