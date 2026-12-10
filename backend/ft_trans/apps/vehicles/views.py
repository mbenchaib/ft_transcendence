from django.http import FileResponse
from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, mixins, viewsets
from rest_framework.authentication import SessionAuthentication
from rest_framework.decorators import action
from rest_framework.pagination import PageNumberPagination
from rest_framework.parsers import MultiPartParser

from .filters import VehicleFilter
from .models import Vehicle, VehicleDocument
from .permissions import ModelPermissions, VehicleDocumentPermissions
from .serializers import VehicleDocumentSerializer, VehicleSerializer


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


# /api/vehicles/<vehicle_pk>/documents/: list, upload, download, delete. no edit: delete and upload again
class VehicleDocumentViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, mixins.DestroyModelMixin,
                             viewsets.GenericViewSet):
    serializer_class = VehicleDocumentSerializer
    authentication_classes = [SessionAuthentication]
    permission_classes = [VehicleDocumentPermissions]
    parser_classes = [MultiPartParser]

    def get_vehicle(self):
        return get_object_or_404(Vehicle, pk=self.kwargs['vehicle_pk'])

    def get_queryset(self):
        return VehicleDocument.objects.filter(vehicle_id=self.kwargs['vehicle_pk']).select_related('uploaded_by')

    def list(self, request, *args, **kwargs):
        self.get_vehicle()
        return super().list(request, *args, **kwargs)

    def perform_create(self, serializer):
        serializer.save(vehicle=self.get_vehicle(), uploaded_by=self.request.user)

    @action(detail=True, methods=['get'])
    def download(self, request, *args, **kwargs):
        document = self.get_object()
        return FileResponse(document.file.open('rb'), as_attachment=True, filename=document.original_name,
                            content_type=document.mime_type)
