from django.utils import timezone
from rest_framework import serializers

from .models import FIRST_YEAR, Vehicle, normalize_plate


class VehicleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehicle
        fields = [
            'id', 'plate', 'brand', 'model', 'year', 'fuel', 'transmission',
            'seats', 'mileage', 'price_per_day', 'status', 'created_at',
        ]
        read_only_fields = ['id', 'created_at']
        extra_kwargs = {'plate': {'validators': []}}

    def validate_plate(self, value):
        plate = normalize_plate(value)
        same_plate = Vehicle.objects.filter(plate=plate)
        if self.instance:
            same_plate = same_plate.exclude(pk=self.instance.pk)
        if same_plate.exists():
            raise serializers.ValidationError('A vehicle with this plate already exists.')
        return plate

    def validate_year(self, value):
        last_year = timezone.now().year + 1
        if value > last_year:
            raise serializers.ValidationError(f'Year must be between {FIRST_YEAR} and {last_year}.')
        return value

    def validate_mileage(self, value):
        if self.instance and value < self.instance.mileage:
            raise serializers.ValidationError(f'Mileage cannot go down (currently {self.instance.mileage} km).')
        return value
