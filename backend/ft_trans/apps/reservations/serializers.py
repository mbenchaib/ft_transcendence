from django.utils import timezone
from rest_framework import serializers

from apps.vehicles.models import Vehicle

from .models import Note, Payment, Reservation, StatusChange
from .services import allowed_actions


class CarSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()

    class Meta:
        model = Vehicle
        fields = ['id', 'name', 'plate']

    def get_name(self, vehicle):
        return f'{vehicle.brand} {vehicle.model}'


class ReservationSerializer(serializers.ModelSerializer):
    customer = serializers.SerializerMethodField()
    car = serializers.PrimaryKeyRelatedField(source='vehicle', queryset=Vehicle.objects.all())
    days = serializers.IntegerField(read_only=True)
    amount_paid = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    amount_left = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    payment_status = serializers.CharField(read_only=True)
    is_late = serializers.BooleanField(read_only=True)
    created_by = serializers.SerializerMethodField()
    actions = serializers.SerializerMethodField()

    class Meta:
        model = Reservation
        fields = [
            'id', 'customer', 'car', 'start_date', 'end_date', 'days', 'price_per_day', 'total_price',
            'amount_paid', 'amount_left', 'payment_status', 'status', 'is_late', 'start_mileage', 'end_mileage',
            'returned_on', 'created_by', 'created_at', 'actions',
        ]
        read_only_fields = ['price_per_day', 'total_price', 'status', 'start_mileage', 'end_mileage', 'returned_on',
                            'created_at']

    def get_customer(self, reservation):
        return None

    def get_actions(self, reservation):
        request = self.context.get('request')
        if request is None or not request.user.has_perm('reservations.change_reservation'):
            return []
        return allowed_actions(reservation)

    def get_created_by(self, reservation):
        return reservation.created_by.email if reservation.created_by else None

    def to_representation(self, reservation):
        data = super().to_representation(reservation)
        data['car'] = CarSerializer(reservation.vehicle).data
        return data

    def validate_car(self, vehicle):
        if vehicle.status != Vehicle.Status.AVAILABLE:
            raise serializers.ValidationError(f'This vehicle is not available ({vehicle.get_status_display().lower()}).')
        return vehicle

    def validate(self, data):
        start = data.get('start_date') or getattr(self.instance, 'start_date', None)
        end = data.get('end_date') or getattr(self.instance, 'end_date', None)
        if end <= start:
            raise serializers.ValidationError({'end_date': 'The return date must be after the pickup date.'})
        if 'start_date' in data and start < timezone.localdate():
            raise serializers.ValidationError({'start_date': 'The pickup date cannot be in the past.'})
        return data


class StatusChangeSerializer(serializers.ModelSerializer):
    changed_by = serializers.SerializerMethodField()

    class Meta:
        model = StatusChange
        fields = ['from_status', 'to_status', 'changed_by', 'reason', 'changed_at']

    def get_changed_by(self, change):
        return change.changed_by.email if change.changed_by else None


class StartSerializer(serializers.Serializer):
    start_mileage = serializers.IntegerField(min_value=0)


class ReturnSerializer(serializers.Serializer):
    end_mileage = serializers.IntegerField(min_value=0)


class CancelSerializer(serializers.Serializer):
    reason = serializers.CharField(max_length=255)


class PaymentSerializer(serializers.ModelSerializer):
    received_by = serializers.SerializerMethodField()

    class Meta:
        model = Payment
        fields = ['id', 'amount', 'method', 'received_by', 'paid_at']
        read_only_fields = ['paid_at']

    def get_received_by(self, payment):
        return payment.received_by.email if payment.received_by else None


class NoteSerializer(serializers.ModelSerializer):
    author = serializers.SerializerMethodField()

    class Meta:
        model = Note
        fields = ['id', 'text', 'author', 'created_at']
        read_only_fields = ['created_at']

    def get_author(self, note):
        return note.author.email if note.author else None
