from django.urls import reverse
from django.utils import timezone
from rest_framework import serializers

from .models import FIRST_YEAR, Vehicle, VehicleDocument, normalize_plate
from .validation import check_upload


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


class VehicleDocumentSerializer(serializers.ModelSerializer):
    file = serializers.FileField(write_only=True)
    uploaded_by = serializers.SerializerMethodField()
    download_url = serializers.SerializerMethodField()

    class Meta:
        model = VehicleDocument
        fields = ['id', 'kind', 'file', 'original_name', 'mime_type', 'size', 'uploaded_by', 'uploaded_at',
                  'download_url']
        read_only_fields = ['id', 'original_name', 'mime_type', 'size', 'uploaded_at']

    def get_uploaded_by(self, document):
        return document.uploaded_by.email if document.uploaded_by else None

    def get_download_url(self, document):
        return reverse('vehicle-document-download', args=[document.vehicle_id, document.pk])

    def validate(self, data):
        upload = data['file']
        mime_type, extension = check_upload(upload)
        data['original_name'] = upload.name[:200]
        data['mime_type'] = mime_type
        data['size'] = upload.size
        # the extension on disk comes from the content, not from the name sent
        upload.name = f'document{extension}'
        return data
