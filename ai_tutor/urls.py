from django.urls import path
from ai_tutor.views import AskTutorAPIView

urlpatterns = [
    path("ask/", AskTutorAPIView.as_view()),
]
