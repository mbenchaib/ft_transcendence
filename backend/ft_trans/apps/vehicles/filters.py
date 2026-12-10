import django_filters

from .models import Vehicle


class VehicleFilter(django_filters.FilterSet):
    # ?status=available&status=maintenance -> either one
    status = django_filters.MultipleChoiceFilter(choices=Vehicle.Status.choices)
    brand = django_filters.CharFilter(field_name='brand', lookup_expr='iexact')
    seats_min = django_filters.NumberFilter(field_name='seats', lookup_expr='gte')
    year_min = django_filters.NumberFilter(field_name='year', lookup_expr='gte')
    year_max = django_filters.NumberFilter(field_name='year', lookup_expr='lte')
    price_min = django_filters.NumberFilter(field_name='price_per_day', lookup_expr='gte')
    price_max = django_filters.NumberFilter(field_name='price_per_day', lookup_expr='lte')

    class Meta:
        model = Vehicle
        fields = ['status', 'fuel', 'transmission']
