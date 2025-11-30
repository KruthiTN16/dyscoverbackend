from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import RunAssessmentSerializer
from .services.risk_engine import run_full_risk_pipeline

class RunAssessmentView(APIView):
    """
    POST -> run numeric, text, fusion model inference
    """
    def post(self, request):
        ser = RunAssessmentSerializer(data=request.data)
        ser.is_valid(raise_exception=True)

        questionnaire = ser.validated_data.get("questionnaire", {})
        parent_concern = ser.validated_data.get("parent_concern", "")
        location = ser.validated_data.get("location")  # dict or None

        try:
            result = run_full_risk_pipeline(questionnaire, parent_concern, location=location)
            return Response(result, status=status.HTTP_200_OK)
        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
