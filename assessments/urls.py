from django.urls import path
from . import views

app_name = "assessments"

urlpatterns = [
    # placeholder health-check / root for the assessments app
    path("", views.index, name="index"),
]

