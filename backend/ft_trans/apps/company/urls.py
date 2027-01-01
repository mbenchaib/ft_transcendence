from django.urls import path
from rest_framework.routers import SimpleRouter

from .views import CompanySettingsView, RoleViewSet

router = SimpleRouter(trailing_slash=False)
router.register('roles', RoleViewSet, basename='role')

urlpatterns = [
    path('settings', CompanySettingsView.as_view(), name='company-settings'),
    *router.urls,
]
