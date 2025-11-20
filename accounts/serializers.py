# accounts/serializers.py
from rest_framework import serializers
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    # optional child info - will attempt to create a child if provided
    child = serializers.DictField(child=serializers.CharField(), required=False)

    class Meta:
        model = User
        # adapt these fields if your User uses username/email differently
        fields = ("id", "username", "first_name", "last_name", "email", "password", "child")

    def create(self, validated_data):
        child_data = validated_data.pop("child", None)
        password = validated_data.pop("password")
        user = User.objects.create(**validated_data)
        user.set_password(password)
        user.save()

        # Try to create a Child model instance if available.
        if child_data:
            try:
                # primary try: students app (if/when you move Child model)
                from students.models import Child as ChildModel
            except Exception:
                try:
                    from core.models import Child as ChildModel
                except Exception:
                    ChildModel = None

            if ChildModel:
                # map keys if they differ; expect keys: name, age, grade, school
                # convert age if present
                if "age" in child_data:
                    try:
                        child_data["age"] = int(child_data["age"])
                    except Exception:
                        pass
                ChildModel.objects.create(parent=user, **child_data)

        return user


class RegisterResponseSerializer(serializers.Serializer):
    user = RegisterSerializer()
    access = serializers.CharField()
    refresh = serializers.CharField()
