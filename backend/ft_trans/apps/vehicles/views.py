from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, viewsets
from rest_framework.authentication import SessionAuthentication
from rest_framework.pagination import PageNumberPagination

from .filters import VehicleFilter
from .models import Vehicle
from .permissions import ModelPermissions
from .serializers import VehicleSerializer


class VehiclePagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


class VehicleViewSet(viewsets.ModelViewSet):
    queryset = Vehicle.objects.all()
    serializer_class = VehicleSerializer
    authentication_classes = [SessionAuthentication]
    permission_classes = [ModelPermissions]
    pagination_class = VehiclePagination
    http_method_names = ['get', 'post', 'patch', 'delete', 'head', 'options']

    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = VehicleFilter
    search_fields = ['plate', 'brand', 'model']
    ordering_fields = ['plate', 'brand', 'year', 'price_per_day', 'mileage', 'created_at']
