# accounts/urls.py
from django.urls import path
from .views import RegisterView, me_view
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .token_serializers import MyTokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView as BaseTokenView

class MyTokenView(BaseTokenView):
    serializer_class = MyTokenObtainPairSerializer

urlpatterns = [
    path("register/", RegisterView.as_view(), name="account-register"),
    path("token/", MyTokenView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("me/", me_view, name="account-me"),
]
