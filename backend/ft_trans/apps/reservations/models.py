from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class Reservation(models.Model):

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        CONFIRMED = 'confirmed', 'Confirmed'
        ONGOING = 'ongoing', 'Ongoing'
        COMPLETED = 'completed', 'Completed'
        CANCELLED = 'cancelled', 'Cancelled'

    ACTIVE = [Status.PENDING, Status.CONFIRMED, Status.ONGOING]
    EDITABLE = [Status.PENDING, Status.CONFIRMED]

    vehicle = models.ForeignKey('vehicles.Vehicle', on_delete=models.PROTECT, related_name='reservations')
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='+'
    )
    start_date = models.DateField()
    end_date = models.DateField()
    price_per_day = models.DecimalField(max_digits=8, decimal_places=2)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    start_mileage = models.PositiveIntegerField(null=True, blank=True)
    end_mileage = models.PositiveIntegerField(null=True, blank=True)
    returned_on = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-start_date', '-id']

    def __str__(self):
        return f'#{self.pk} {self.vehicle.plate} {self.start_date} -> {self.end_date}'

    @property
    def days(self):
        return (self.end_date - self.start_date).days

    @property
    def amount_paid(self):
        if hasattr(self, 'paid_total'):
            return self.paid_total
        return self.payments.aggregate(total=models.Sum('amount'))['total'] or Decimal('0')

    @property
    def amount_left(self):
        return self.total_price - self.amount_paid

    @property
    def payment_status(self):
        if self.amount_paid <= 0:
            return 'unpaid'
        if self.amount_left <= 0:
            return 'paid'
        return 'partial'

    @property
    def is_late(self):
        return self.status == self.Status.ONGOING and self.end_date < timezone.localdate()


class Payment(models.Model):
    class Method(models.TextChoices):
        CASH = 'cash', 'Cash'
        CARD = 'card', 'Card'
        TRANSFER = 'transfer', 'Transfer'

    reservation = models.ForeignKey(Reservation, on_delete=models.PROTECT, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    method = models.CharField(max_length=20, choices=Method.choices)
    received_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='+'
    )
    paid_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['paid_at', 'id']

    def __str__(self):
        return f'{self.amount} for reservation #{self.reservation_id}'


class StatusChange(models.Model):
    reservation = models.ForeignKey(Reservation, on_delete=models.CASCADE, related_name='history')
    from_status = models.CharField(max_length=20, choices=Reservation.Status.choices, blank=True)
    to_status = models.CharField(max_length=20, choices=Reservation.Status.choices)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='+'
    )
    reason = models.CharField(max_length=255, blank=True)
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['changed_at', 'id']

    def __str__(self):
        return f'#{self.reservation_id}: {self.from_status or "-"} -> {self.to_status}'


class Note(models.Model):
    reservation = models.ForeignKey(Reservation, on_delete=models.CASCADE, related_name='notes')
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='+'
    )
    text = models.TextField(max_length=2000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at', 'id']

    def __str__(self):
        return f'Note #{self.pk} on reservation #{self.reservation_id}'
