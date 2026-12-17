from django.db import transaction
from django.db.models import Sum
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from apps.vehicles.models import Vehicle
from config.exceptions import Conflict

from .models import Payment, Reservation, StatusChange

Status = Reservation.Status

TRANSITIONS = {
    'confirm': ([Status.PENDING], Status.CONFIRMED, 'confirmed'),
    'start': ([Status.CONFIRMED], Status.ONGOING, 'started'),
    'return': ([Status.ONGOING], Status.COMPLETED, 'returned'),
    'cancel': ([Status.PENDING, Status.CONFIRMED], Status.CANCELLED, 'cancelled'),
}


def allowed_actions(reservation):
    return [action for action, (sources, _, _) in TRANSITIONS.items() if reservation.status in sources]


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
        reservation = serializer.save(price_per_day=price, total_price=price * (end - start).days, **extra)
        if instance is None:
            StatusChange.objects.create(reservation=reservation, to_status=reservation.status,
                                        changed_by=extra.get('created_by'))
    return reservation


def _lock(reservation, action):
    reservation = Reservation.objects.select_for_update().select_related('vehicle').get(pk=reservation.pk)
    sources, _, done = TRANSITIONS[action]
    if reservation.status not in sources:
        raise Conflict(f'A {reservation.get_status_display().lower()} reservation cannot be {done}.')
    return reservation


def _move(reservation, action, user, reason=''):
    target = TRANSITIONS[action][1]
    StatusChange.objects.create(reservation=reservation, from_status=reservation.status, to_status=target,
                                changed_by=user, reason=reason)
    reservation.status = target
    reservation.save()
    return reservation


def confirm(reservation, user):
    with transaction.atomic():
        return _move(_lock(reservation, 'confirm'), 'confirm', user)


def start(reservation, user, start_mileage):
    with transaction.atomic():
        reservation = _lock(reservation, 'start')
        today = timezone.localdate()
        if not reservation.start_date <= today < reservation.end_date:
            raise ValidationError(
                f'The car can be picked up from {reservation.start_date} until the day before {reservation.end_date}.'
            )
        vehicle = Vehicle.objects.select_for_update().get(pk=reservation.vehicle_id)
        if start_mileage < vehicle.mileage:
            raise ValidationError(
                {'start_mileage': f'Mileage cannot be lower than the car\'s current mileage ({vehicle.mileage} km).'}
            )
        vehicle.mileage = start_mileage
        vehicle.save(update_fields=['mileage'])
        reservation.start_mileage = start_mileage
        return _move(reservation, 'start', user)


def return_car(reservation, user, end_mileage):
    with transaction.atomic():
        reservation = _lock(reservation, 'return')
        vehicle = Vehicle.objects.select_for_update().get(pk=reservation.vehicle_id)
        minimum = max(reservation.start_mileage or 0, vehicle.mileage)
        if end_mileage < minimum:
            raise ValidationError({'end_mileage': f'Mileage cannot be lower than {minimum} km.'})
        vehicle.mileage = end_mileage
        vehicle.save(update_fields=['mileage'])
        today = timezone.localdate()
        late_days = max(0, (today - reservation.end_date).days)
        reservation.total_price += reservation.price_per_day * late_days
        reservation.end_mileage = end_mileage
        reservation.returned_on = today
        return _move(reservation, 'return', user)


def cancel(reservation, user, reason):
    with transaction.atomic():
        return _move(_lock(reservation, 'cancel'), 'cancel', user, reason)


def add_payment(reservation, user, amount, method):
    with transaction.atomic():
        reservation = Reservation.objects.select_for_update().get(pk=reservation.pk)
        if reservation.status == Status.CANCELLED:
            raise Conflict('A cancelled reservation cannot receive payments.')
        paid = reservation.payments.aggregate(total=Sum('amount'))['total'] or 0
        left = reservation.total_price - paid
        if amount > left:
            raise ValidationError({'amount': f'Only {left} is left to pay.'})
        return Payment.objects.create(reservation=reservation, amount=amount, method=method, received_by=user)
