from rest_framework import serializers
from phonenumber_field.serializerfields import PhoneNumberField

from .models import Client, normalize

class ClientSerializer(serializers.ModelSerializer):
    phone = PhoneNumberField(region="MA")

    class Meta:
        model = Client
        fields = [
            "id",
            "first_name",
            "last_name",
            "email",
            "phone",
            "lacart",
            "passport",
            "driver_licence",
            "created_at",
        ]
        read_only_fields = ["created_at", "id"]

    def validate_email(self, value):
        value = value.strip().lower()
        clients = Client.objects.filter(email__iexact=value)
        if self.instance:
            clients = clients.exclude(pk=self.instance.pk)
        if clients.exists():
            raise serializers.ValidationError("Email already registered.")
        return value

    def validate(self, attrs):
        for field in ("lacart", "passport"):
            if field in attrs:
                attrs[field] = normalize(attrs[field]) or None if attrs[field] else None

        lacart = attrs.get("lacart", getattr(self.instance, "lacart", None))
        passport = attrs.get("passport", getattr(self.instance, "passport", None))

        if not (lacart and normalize(lacart)) and not (passport and normalize(passport)):
            raise serializers.ValidationError("At least one of lacart or passport must be provided.")

        return attrs

    def create(self, validated_data):
        owner = validated_data.pop("owner")
        return Client.objects.create(owner=owner, **validated_data)