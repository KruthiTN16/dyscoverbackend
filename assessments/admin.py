# assessments/admin.py
from django.contrib import admin
from django.utils.text import Truncator

# Import models (must exist)
from . import models


def _field_exists(model, name):
    try:
        model._meta.get_field(name)
        return True
    except Exception:
        return False


def _first_n_fields(model, n=3, exclude=None):
    exclude = set(exclude or [])
    names = []
    for f in model._meta.fields:
        if f.name in exclude:
            continue
        # skip auto PK display if possible (but allow id if nothing else)
        names.append(f.name)
        if len(names) >= n:
            break
    return names


def _safe_list_display(model, preferred):
    # Return preferred field names that actually exist, fallback to first fields
    available = [p for p in preferred if _field_exists(model, p)]
    if not available:
        # Ensure we at least return some fields
        available = _first_n_fields(model, n=3, exclude=[])
    return tuple(available)


def _safe_list_filter(model, preferred):
    return tuple(p for p in preferred if _field_exists(model, p))


# --------------------------
# Questionnaire admin
# --------------------------
Questionnaire = models.Questionnaire
@admin.register(Questionnaire)
class QuestionnaireAdmin(admin.ModelAdmin):
    list_display = _safe_list_display(Questionnaire, ("id", "title", "created_at"))
    search_fields = tuple(n for n in ("title", "description") if _field_exists(Questionnaire, n))
    readonly_fields = tuple(n for n in ("created_at",) if _field_exists(Questionnaire, n))


# --------------------------
# Assessment admin
# --------------------------
Assessment = models.Assessment
@admin.register(Assessment)
class AssessmentAdmin(admin.ModelAdmin):
    # prefer these; will fallback automatically
    list_display = _safe_list_display(Assessment, ("id", "parent", "child", "questionnaire", "created_at"))
    list_filter = _safe_list_filter(Assessment, ("questionnaire", "created_at"))
    search_fields = tuple(n for n in ("parent__email", "child__name") if n.split("__")[0] in [f.name for f in Assessment._meta.fields] or "__" in n)
    readonly_fields = tuple(n for n in ("created_at",) if _field_exists(Assessment, n))


# --------------------------
# RiskResult admin
# --------------------------
RiskResult = models.RiskResult
@admin.register(RiskResult)
class RiskResultAdmin(admin.ModelAdmin):
    list_display = _safe_list_display(RiskResult, ("id", "assessment", "score", "risk_label"))
    list_filter = _safe_list_filter(RiskResult, ("risk_label",))
    search_fields = tuple(n for n in ("assessment__parent__email", "assessment__child__name") if "__" in n or True)


# --------------------------
# ConcernAnalysis admin (safely display text preview + optional sentiment/risk)
# --------------------------
ConcernAnalysis = models.ConcernAnalysis
@admin.register(ConcernAnalysis)
class ConcernAnalysisAdmin(admin.ModelAdmin):
    # prefer id, created_at, text, sentiment, risk_label
    list_display = _safe_list_display(ConcernAnalysis, ("id", "created_at", "short_text", "sentiment", "risk_label"))

    # only include filters that correspond to real fields
    list_filter = _safe_list_filter(ConcernAnalysis, ("sentiment", "risk_label", "created_at"))

    search_fields = tuple(n for n in ("text", "parent__email") if _field_exists(ConcernAnalysis, n.split("__")[0]) or "__" in n)
    readonly_fields = tuple(n for n in ("created_at",) if _field_exists(ConcernAnalysis, n))

    def short_text(self, obj):
        # If model has attribute 'text', show truncated preview; else fallback to str(obj)
        txt = getattr(obj, "text", None)
        if not txt:
            return Truncator(str(obj)).chars(60)
        return Truncator(txt).chars(60)

    short_text.short_description = "Text (preview)"
