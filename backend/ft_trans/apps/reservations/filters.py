import django_filters
from django.db.models import F, Q
from django.utils import timezone
from rest_framework.filters import OrderingFilter

from .models import Reservation

Status = Reservation.Status

PAYMENT_STATUSES = [('unpaid', 'Unpaid'), ('partial', 'Partial'), ('paid', 'Paid')]


class ReservationFilter(django_filters.FilterSet):
    status = django_filters.MultipleChoiceFilter(choices=Status.choices)
    car = django_filters.NumberFilter(field_name='vehicle')
    late = django_filters.BooleanFilter(method='filter_late')
    payment_status = django_filters.MultipleChoiceFilter(choices=PAYMENT_STATUSES, method='filter_payment_status')
    pickup_today = django_filters.BooleanFilter(method='filter_pickup_today')
    return_today = django_filters.BooleanFilter(method='filter_return_today')
    to = django_filters.DateFilter(field_name='start_date', lookup_expr='lte')

    class Meta:
        model = Reservation
        fields = []

    def filter_late(self, queryset, name, value):
        late = Q(status=Status.ONGOING, end_date__lt=timezone.localdate())
        return queryset.filter(late) if value else queryset.exclude(late)

    def filter_payment_status(self, queryset, name, values):
        conditions = {
            'unpaid': Q(paid_total__lte=0),
            'paid': Q(paid_total__gt=0, paid_total__gte=F('total_price')),
            'partial': Q(paid_total__gt=0, paid_total__lt=F('total_price')),
        }
        wanted = Q()
        for value in values:
            wanted |= conditions[value]
        return queryset.filter(wanted)

    def filter_pickup_today(self, queryset, name, value):
        pickup = Q(status__in=[Status.PENDING, Status.CONFIRMED], start_date=timezone.localdate())
        return queryset.filter(pickup) if value else queryset.exclude(pickup)

    def filter_return_today(self, queryset, name, value):
        returning = Q(status=Status.ONGOING, end_date=timezone.localdate())
        return queryset.filter(returning) if value else queryset.exclude(returning)


ReservationFilter.base_filters['from'] = django_filters.DateFilter(field_name='end_date', lookup_expr='gt')


class StableOrderingFilter(OrderingFilter):
    def get_ordering(self, request, queryset, view):
        ordering = super().get_ordering(request, queryset, view)
        return [*ordering, '-id'] if ordering else ordering
