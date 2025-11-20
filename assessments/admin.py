# assessments/admin.py
from django.contrib import admin
from .models import Questionnaire, Assessment, RiskResult, ConcernAnalysis

@admin.register(Questionnaire)
class QuestionnaireAdmin(admin.ModelAdmin):
    list_display = ("slug", "title", "created_at")
    readonly_fields = ("created_at",)

@admin.register(Assessment)
class AssessmentAdmin(admin.ModelAdmin):
    list_display = ("student_name", "parent", "questionnaire", "created_at")
    readonly_fields = ("created_at",)

@admin.register(RiskResult)
class RiskResultAdmin(admin.ModelAdmin):
    list_display = ("assessment", "risk_score", "risk_level", "method", "created_at")
    readonly_fields = ("created_at",)

@admin.register(ConcernAnalysis)
class ConcernAnalysisAdmin(admin.ModelAdmin):
    # display the convenient sentiment fields, not a non-existent 'sentiment'
    list_display = ("assessment", "sentiment_label", "sentiment_score", "created_at")
    readonly_fields = ("created_at", "analysis")
    # nice pretty formatting for the JSON if you want (optional)
    def analysis_pretty(self, obj):
        import json
        return json.dumps(obj.analysis, indent=2, ensure_ascii=False)
    analysis_pretty.short_description = "Analysis (pretty)"
