# students/urls.py
from django.urls import path
from . import views

app_name = "students"

urlpatterns = [
    # placeholder health check endpoint for the students app
    path("", views.index, name="index"),
]
