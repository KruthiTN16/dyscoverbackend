# ml_inference/serializers.py
from rest_framework import serializers

class RunAssessmentSerializer(serializers.Serializer):
    questionnaire = serializers.DictField(child=serializers.IntegerField(min_value=0, max_value=4), required=False)
    parent_concern = serializers.CharField(allow_blank=True, required=False)
    age = serializers.IntegerField(required=False)
    location = serializers.DictField(
        child=serializers.FloatField(),
        required=False,
        help_text="{'lat': 12.34, 'lon': 56.78}"
    )
