from decimal import Decimal

from django.db.models import DecimalField, Sum, Value
from django.db.models.functions import Coalesce
from rest_framework import mixins, viewsets
from rest_framework.authentication import SessionAuthentication
from rest_framework.pagination import PageNumberPagination

from apps.vehicles.permissions import ModelPermissions
from config.exceptions import Conflict

from .models import Reservation
from .serializers import ReservationSerializer
from .services import save_booking


class ReservationPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


class ReservationViewSet(mixins.CreateModelMixin, mixins.ListModelMixin, mixins.RetrieveModelMixin,
                         mixins.UpdateModelMixin, viewsets.GenericViewSet):
    serializer_class = ReservationSerializer
    authentication_classes = [SessionAuthentication]
    permission_classes = [ModelPermissions]
    pagination_class = ReservationPagination
    http_method_names = ['get', 'post', 'patch', 'head', 'options']

    def get_queryset(self):
        paid = Coalesce(Sum('payments__amount'), Value(Decimal('0')),
                        output_field=DecimalField(max_digits=10, decimal_places=2))
        return (Reservation.objects.select_related('vehicle', 'created_by').annotate(paid_total=paid)
                .order_by('-start_date', '-id'))

    def perform_create(self, serializer):
        save_booking(serializer, created_by=self.request.user)

    def perform_update(self, serializer):
        reservation = serializer.instance
        if reservation.status not in Reservation.EDITABLE:
            raise Conflict(f'A {reservation.get_status_display().lower()} reservation cannot be changed.')
        save_booking(serializer)
