from rest_framework import serializers

from .models import CompanySettings, Role


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ['id', 'key', 'name', 'permissions']


class CompanySettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanySettings
        fields = ['name', 'currency', 'tax_rate', 'default_bond', 'rental_terms']
