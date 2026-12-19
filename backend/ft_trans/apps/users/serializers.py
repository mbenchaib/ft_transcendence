from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import User


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["id", "first_name", "last_name", "email", "password", "photo"]

    def validate_password(self, value):
        validate_password(value)
        return value

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already registered.")
        return value

    def create(self, validated_data):
        is_staff = validated_data.pop("is_staff", False)
        boss = validated_data.pop("boss", None)
        photo = validated_data.pop("photo", None)
        return User.objects.create_user(
            username=validated_data["email"],
            email=validated_data["email"],
            password=validated_data["password"],
            first_name=validated_data["first_name"],
            last_name=validated_data["last_name"],
            is_staff=is_staff,
            boss=boss,
            photo=photo,
        )


class EmployeeUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "first_name", "last_name", "email", "is_active", "photo"]
        read_only_fields = ["id"]

    def validate_email(self, value):
        employees = User.objects.filter(email=value)
        if self.instance:
            employees = employees.exclude(pk=self.instance.pk)
        if employees.exists():
            raise serializers.ValidationError("Email already registered.")
        return value


class OwnerProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "first_name", "last_name", "email", "photo"]
        read_only_fields = ["id"]

    def validate_email(self, value):
        owners = User.objects.filter(email=value)
        if self.instance:
            owners = owners.exclude(pk=self.instance.pk)
        if owners.exists():
            raise serializers.ValidationError("Email already registered.")
        return value