# assessments/models.py
from django.db import models
from django.conf import settings

class Questionnaire(models.Model):
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class Assessment(models.Model):
    parent = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="assessments")
    student_name = models.CharField(max_length=200)
    questionnaire = models.ForeignKey(Questionnaire, on_delete=models.SET_NULL, null=True, blank=True)
    answers = models.JSONField(default=dict, blank=True)  # store question->answer map
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student_name} ({self.parent})"

class RiskResult(models.Model):
    assessment = models.OneToOneField(Assessment, on_delete=models.CASCADE, related_name="risk_result")
    risk_score = models.FloatField(default=0.0)
    risk_level = models.CharField(max_length=50, blank=True)
    method = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.assessment} - {self.risk_level} ({self.risk_score:.2f})"

class ConcernAnalysis(models.Model):
    """
    Stores full NLP output (json) and convenient sentiment fields for admin & UI.
    """
    assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE, related_name="concern_analyses")
    # full NLP output (keywords, entities, labels, etc.)
    analysis = models.JSONField(default=dict, blank=True)
    # quick convenience fields
    sentiment_label = models.CharField(max_length=50, blank=True, null=True)
    sentiment_score = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"ConcernAnalysis for {self.assessment}"

    class Meta:
        ordering = ("-created_at",)
