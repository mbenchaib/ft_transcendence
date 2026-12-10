import uuid
from pathlib import PurePath

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models, transaction
from django.utils import timezone

FIRST_YEAR = 1990

# from "12345 a 6" to "12345A6"
def normalize_plate(val):
    return ''.join(val.split()).upper()

class   Vehicle(models.Model):

    class Fuel(models.TextChoices):
        PETROL = 'petrol', 'Petrol'
        DIESEL = 'diesel', 'Diesel'
        HYBRID = 'hybrid', 'Hybrid'
        ELECTRIC = 'electric', 'Electric'

    class Transmission(models.TextChoices):
        MANUAL = 'manual', 'Manual'
        AUTOMATIC = 'automatic', 'Automatic'

    class Status(models.TextChoices):
        AVAILABLE = 'available', 'Available'
        MAINTENANCE = 'maintenance', 'Maintenance'
        INACTIVE = 'inactive', 'Inactive'

    plate = models.CharField(max_length=20, unique=True)
    brand = models.CharField(max_length=50)
    model = models.CharField(max_length=50)
    year = models.PositiveSmallIntegerField(validators=[MinValueValidator(FIRST_YEAR)])
    fuel = models.CharField(max_length=10, choices=Fuel.choices, default=Fuel.PETROL)
    transmission = models.CharField(max_length=10, choices=Transmission.choices, default=Transmission.MANUAL)
    seats = models.PositiveSmallIntegerField(default=5, validators=[MinValueValidator(1), MaxValueValidator(9)])
    mileage = models.PositiveIntegerField(default=0)
    price_per_day = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(1)])
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.AVAILABLE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['plate']
    def save(self, *args, **kwargs):
        self.plate = normalize_plate(self.plate)
        self.brand = self.brand.strip().capitalize()
        super().save(*args, **kwargs)
    def __str__(self):
        return f'{self.brand} {self.model} ({self.plate})'


# vehicles/2026/12/<random>.pdf: the name sent by the client is never used on disk
def document_path(document, filename):
    return f'vehicles/{timezone.now():%Y/%m}/{uuid.uuid4().hex}{PurePath(filename).suffix.lower()}'


class VehicleDocument(models.Model):

    class Kind(models.TextChoices):
        PHOTO = 'photo', 'Photo'
        REGISTRATION = 'registration', 'Registration'
        INSURANCE = 'insurance', 'Insurance'
        OTHER = 'other', 'Other'

    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='documents')
    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.OTHER)
    file = models.FileField(upload_to=document_path, max_length=200)
    original_name = models.CharField(max_length=200)
    mime_type = models.CharField(max_length=50)
    size = models.PositiveIntegerField()
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='+'
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-uploaded_at', '-id']

    def __str__(self):
        return f'{self.original_name} ({self.vehicle.plate})'


# when a document row is deleted (alone or with its car), remove its file too.
# after commit: if the delete is rolled back, the file must still be there
def delete_document_file(sender, instance, **kwargs):
    name, storage = instance.file.name, instance.file.storage
    transaction.on_commit(lambda: storage.delete(name))