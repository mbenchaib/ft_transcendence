from decimal import Decimal

from django.db.models import DecimalField, Sum, Value
from django.db.models.functions import Coalesce
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, mixins, status, viewsets
from rest_framework.authentication import SessionAuthentication
from rest_framework.decorators import action
from rest_framework.generics import get_object_or_404
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

from apps.vehicles.permissions import ModelPermissions
from config.exceptions import Conflict

from . import services
from .filters import ReservationFilter, StableOrderingFilter
from .models import Reservation
from .permissions import ChangePermissions
from .serializers import (CancelSerializer, NoteSerializer, PaymentSerializer, ReservationSerializer,
                          ReturnSerializer, StartSerializer, StatusChangeSerializer)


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
    http_method_names = ['get', 'post', 'patch', 'delete', 'head', 'options']

    filter_backends = [DjangoFilterBackend, filters.SearchFilter, StableOrderingFilter]
    filterset_class = ReservationFilter
    search_fields = ['vehicle__plate', 'vehicle__brand', 'vehicle__model']
    ordering_fields = ['start_date', 'end_date', 'total_price', 'created_at']

    def get_queryset(self):
        paid = Coalesce(Sum('payments__amount'), Value(Decimal('0')),
                        output_field=DecimalField(max_digits=10, decimal_places=2))
        return (Reservation.objects.select_related('vehicle', 'created_by').annotate(paid_total=paid)
                .order_by('-start_date', '-id'))

    def perform_create(self, serializer):
        services.save_booking(serializer, created_by=self.request.user)

    def perform_update(self, serializer):
        reservation = serializer.instance
        if reservation.status not in Reservation.EDITABLE:
            raise Conflict(f'A {reservation.get_status_display().lower()} reservation cannot be changed.')
        services.save_booking(serializer)

    def respond(self, reservation):
        return Response(self.get_serializer(self.get_queryset().get(pk=reservation.pk)).data)

    def read(self, serializer_class):
        serializer = serializer_class(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        return serializer.validated_data

    # @action(detail=True, methods=['post'], permission_classes=[ChangePermissions])
    # def confirm(self, request, pk=None):
        # return self.respond(services.confirm(self.get_object(), request.user))

    @action(detail=True, methods=['post'], permission_classes=[ChangePermissions])
    def start(self, request, pk=None):
        data = self.read(StartSerializer)
        return self.respond(services.start(self.get_object(), request.user, data['start_mileage']))

    @action(detail=True, methods=['post'], url_path='return', permission_classes=[ChangePermissions])
    def return_car(self, request, pk=None):
        data = self.read(ReturnSerializer)
        return self.respond(services.return_car(self.get_object(), request.user, data['end_mileage']))

    @action(detail=True, methods=['post'], permission_classes=[ChangePermissions])
    def cancel(self, request, pk=None):
        data = self.read(CancelSerializer)
        return self.respond(services.cancel(self.get_object(), request.user, data['reason']))

    @action(detail=True, methods=['get'])
    def history(self, request, pk=None):
        changes = self.get_object().history.select_related('changed_by')
        return Response(StatusChangeSerializer(changes, many=True).data)

    @action(detail=True, methods=['get', 'post'], permission_classes=[ChangePermissions])
    def payments(self, request, pk=None):
        reservation = self.get_object()
        if request.method == 'GET':
            payments = reservation.payments.select_related('received_by')
            return Response(PaymentSerializer(payments, many=True).data)
        data = self.read(PaymentSerializer)
        services.add_payment(reservation, request.user, data['amount'], data['method'])
        response = self.respond(reservation)
        response.status_code = status.HTTP_201_CREATED
        return response

    @action(detail=True, methods=['delete'], url_path=r'payments/(?P<payment_id>\d+)')
    def delete_payment(self, request, pk=None, payment_id=None):
        payment = get_object_or_404(self.get_object().payments, pk=payment_id)
        payment.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=['get', 'post'], permission_classes=[ChangePermissions])
    def notes(self, request, pk=None):
        reservation = self.get_object()
        if request.method == 'GET':
            return Response(NoteSerializer(reservation.notes.select_related('author'), many=True).data)
        data = self.read(NoteSerializer)
        note = reservation.notes.create(author=request.user, text=data['text'])
        return Response(NoteSerializer(note).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['delete'], url_path=r'notes/(?P<note_id>\d+)')
    def delete_note(self, request, pk=None, note_id=None):
        get_object_or_404(self.get_object().notes, pk=note_id).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
