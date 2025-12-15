from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny   # ✅ ADD THIS

from ai_tutor.rag.rag_orchestrator import RAGOrchestrator


class AskTutorAPIView(APIView):
    permission_classes = [AllowAny]   # ✅ ADD THIS LINE

    def post(self, request):
        question = request.data.get("question", "").strip()

        if not question:
            return Response(
                {"ok": False, "message": "Question is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        rag = RAGOrchestrator()
        result = rag.answer(question)

        return Response(result, status=status.HTTP_200_OK)
