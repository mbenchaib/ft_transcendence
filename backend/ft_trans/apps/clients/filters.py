import django_filters

from .models import Client, normalize


class ClientFilter(django_filters.FilterSet):
    first_name = django_filters.CharFilter(field_name="first_name", lookup_expr="icontains")
    last_name = django_filters.CharFilter(field_name="last_name", lookup_expr="icontains")
    email = django_filters.CharFilter(field_name="email", lookup_expr="iexact")
    phone = django_filters.CharFilter(field_name="phone", lookup_expr="iexact")
    lacart = django_filters.CharFilter(method="filter_identifier")
    passport = django_filters.CharFilter(method="filter_identifier")
    driver_licence = django_filters.CharFilter(method="filter_identifier")

    class Meta:
        model = Client
        fields = [
            "first_name",
            "last_name",
            "email",
            "phone",
            "lacart",
            "passport",
            "driver_licence",
        ]

    def filter_identifier(self, queryset, name, value):
        return queryset.filter(**{f"{name}__iexact": normalize(value)})