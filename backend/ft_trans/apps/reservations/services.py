from django.db import transaction

from apps.vehicles.models import Vehicle
from config.exceptions import Conflict

from .models import Reservation


def check_free(vehicle, start, end, exclude=None):
    clashes = Reservation.objects.filter(
        vehicle=vehicle, status__in=Reservation.ACTIVE, start_date__lt=end, end_date__gt=start
    )
    if exclude is not None:
        clashes = clashes.exclude(pk=exclude.pk)
    clash = clashes.first()
    if clash:
        raise Conflict(f'This vehicle is already booked from {clash.start_date} to {clash.end_date}.')


def save_booking(serializer, **extra):
    data = serializer.validated_data
    instance = serializer.instance
    vehicle = data.get('vehicle') or instance.vehicle
    start = data.get('start_date') or instance.start_date
    end = data.get('end_date') or instance.end_date
    with transaction.atomic():
        vehicle = Vehicle.objects.select_for_update().get(pk=vehicle.pk)
        check_free(vehicle, start, end, exclude=instance)
        if instance is None or instance.vehicle_id != vehicle.pk:
            price = vehicle.price_per_day
        else:
            price = instance.price_per_day
        return serializer.save(price_per_day=price, total_price=price * (end - start).days, **extra)
