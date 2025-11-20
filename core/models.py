"""
Compatibility shim for core.models
This file re-exports models moved during refactor so older imports (e.g. core.admin) keep working.
If you later remove/replace core.admin, you can delete this shim.
"""

from django.db import models
from django.conf import settings


# Try to import the real models from their new apps.
# If any import fails, provide a minimal placeholder so Django import doesn't crash during dev.
try:
    from accounts.models import User  # if your User lives in accounts
except Exception:
    User = None

try:
    from students.models import Child
except Exception:
    # minimal placeholder model (so admin import won't crash)
    class Child(models.Model):
        name = models.CharField(max_length=200, blank=True)
        class Meta:
            app_label = "core"

try:
    from assessments.models import Questionnaire, Assessment, RiskResult, ConcernAnalysis
except Exception:
    # placeholders so admin can still import
    class Questionnaire(models.Model):
        title = models.CharField(max_length=255, blank=True)
        slug = models.SlugField(blank=True)
        class Meta:
            app_label = "core"

    class Assessment(models.Model):
         parent = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="assessments")
         student_name = models.CharField(max_length=200)
         created_at = models.DateTimeField(auto_now_add=True)
         class Meta:
            app_label = "core"

    class RiskResult(models.Model):
        assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE, null=True)
        risk_score = models.FloatField(default=0.0)
        risk_level = models.CharField(max_length=50, blank=True)
        method = models.CharField(max_length=50, blank=True)
        created_at = models.DateTimeField(auto_now_add=True)
        class Meta:
            app_label = "core"

    class ConcernAnalysis(models.Model):
        assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE, null=True)
        created_at = models.DateTimeField(auto_now_add=True)
        class Meta:
            app_label = "core"