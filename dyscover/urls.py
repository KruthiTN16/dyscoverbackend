"""
URL configuration for dyscover project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
# dyscover/urls.py
from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from django.http import HttpResponse

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)



urlpatterns = [
    path("admin/", admin.site.urls),
    path("", lambda r: HttpResponse("Dyscover API root. Visit /admin or /api/"), name="root"),
    path("api/accounts/", include("accounts.urls")),  
    path("api/core/", include("core.urls")),
    path("api/students/", include("students.urls")),  # if present
    path("api/assessments/", include("assessments.urls")),  # later
    path("api/ml/", include("ml_inference.urls")),
    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    # if you still forward root to React dev in dev:
    path("", RedirectView.as_view(url="http://localhost:5173/", permanent=False)),
    
    path("api/ai_tutor/", include("ai_tutor.urls")),

]
