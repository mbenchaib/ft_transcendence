from django.contrib.auth.password_validation import validate_password
from phonenumber_field.serializerfields import PhoneNumberField
from rest_framework import serializers
from django.core.exceptions import ValidationError as DjangoValidationError
from .models import User


class UserSerializer(serializers.ModelSerializer):
    number = PhoneNumberField(region="MA", required=False, allow_null=True)
    first_name = serializers.CharField(required=True, allow_blank=False)
    last_name = serializers.CharField(required=True, allow_blank=False)
    password = serializers.CharField(write_only=True, required=True, allow_blank=False)

    class Meta:
        model = User
        fields = [
            "id",
            "first_name",
            "last_name",
            "email",
            "number",
            "password",
            "photo",
            "is_active",
        ]
        read_only_fields = ["id"]

    def validate_email(self, value):
        value = value.strip().lower()
        users = User.objects.filter(email__iexact=value)
        if self.instance:
            users = users.exclude(pk=self.instance.pk)
        if users.exists():
            raise serializers.ValidationError("Email already registered.")
        return value

    def validate_number(self, value):
        if value is None:
            return value

        users = User.objects.filter(number=value)
        if self.instance:
            users = users.exclude(pk=self.instance.pk)
        if users.exists():
            raise serializers.ValidationError("Phone number already registered.")
        return value

    def create(self, validated_data):
        is_staff = validated_data.pop("is_staff", False)
        boss = validated_data.pop("boss", None)

        return User.objects.create_user(
            **validated_data,
            username=validated_data["email"],
            is_staff=is_staff,
            boss=boss,
        )

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)

        for field, value in validated_data.items():
            setattr(instance, field, value)

        if password:
            instance.set_password(password)

        instance.save()
        return instance
    
    def validate(self, attrs):
        password = attrs.get("password")
        if password:
            user_data = {
                "username": attrs.get("email", getattr(self.instance, "username", None)),
                "first_name": attrs.get("first_name", getattr(self.instance, "first_name", "")),
                "last_name": attrs.get("last_name", getattr(self.instance, "last_name", "")),
                "email": attrs.get("email", getattr(self.instance, "email", "")),
            }
            try:
                validate_password(password, user=User(**user_data))
            except DjangoValidationError as exc:
                raise serializers.ValidationError({"password": list(exc.messages)})
        return attrs