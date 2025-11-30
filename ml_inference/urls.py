from django.urls import path
from .views import RunAssessmentView

urlpatterns = [
    path("run-assessment/", RunAssessmentView.as_view()),
]
