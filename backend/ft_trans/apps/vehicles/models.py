from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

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