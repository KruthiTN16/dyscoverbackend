# accounts/serializers.py
from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from students.models import Child  # adjust import path if child model is elsewhere

User = get_user_model()

class ChildSerializer(serializers.ModelSerializer):
    class Meta:
        model = Child
        fields = ("id","name","age","grade","school")

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True)
    child = ChildSerializer(required=False)

    class Meta:
        model = User
        fields = ("id", "username", "email", "first_name", "last_name", "password", "password2", "role", "child")
        read_only_fields = ("id",)

    def validate(self, attrs):
        if attrs.get("password") != attrs.get("password2"):
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return attrs

    def create(self, validated_data):
        child_data = validated_data.pop("child", None)
        validated_data.pop("password2", None)
        password = validated_data.pop("password")
        user = User.objects.create(**validated_data)
        user.set_password(password)
        user.save()
        if child_data:
            # create a child and link to parent if Child model exists
            Child.objects.create(parent=user, **child_data)
        return user

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id","username","email","first_name","last_name","role")
