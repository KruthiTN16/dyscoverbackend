# accounts/views.py
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import RegisterSerializer  # adjust if your file uses a different name
from django.contrib.auth import get_user_model
from rest_framework import status

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """
    POST /api/accounts/register/
    Expected payload: fields required by your RegisterSerializer (email/username/password/role etc.)
    Returns created user + tokens (access + refresh).
    """
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        # create tokens
        refresh = RefreshToken.for_user(user)
        data = {
            "user": serializer.data,
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        }
        return Response(data, status=status.HTTP_201_CREATED)


class MeView(APIView):
    """
    GET /api/accounts/me/ -- returns current user data
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        # Try to use a serializer named UserSerializer or the register serializer
        # Prefer a dedicated UserSerializer if you have one, otherwise fallback
        try:
            from .serializers import UserSerializer
            ser = UserSerializer(request.user)
        except Exception:
            # fallback to minimal data
            ser = {
                "id": request.user.id,
                "username": getattr(request.user, "username", None),
                "email": getattr(request.user, "email", None),
                "role": getattr(request.user, "role", None),
            }
        return Response(ser, status=status.HTTP_200_OK)
