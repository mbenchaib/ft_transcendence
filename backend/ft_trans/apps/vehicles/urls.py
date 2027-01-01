from rest_framework.routers import SimpleRouter

from .views import VehicleDocumentViewSet, VehicleViewSet

router = SimpleRouter()
router.register(r'(?P<vehicle_pk>\d+)/documents', VehicleDocumentViewSet, basename='vehicle-document')
router.register('', VehicleViewSet, basename='vehicle')

urlpatterns = router.urls
