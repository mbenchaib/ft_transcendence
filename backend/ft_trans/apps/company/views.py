from rest_framework import generics, viewsets

from .mixins import PermissionRequiredMixin
from .models import CompanySettings, Role
from .serializers import CompanySettingsSerializer, RoleSerializer


class RoleViewSet(PermissionRequiredMixin, viewsets.ReadOnlyModelViewSet):
    """The company's roles and their permission codes."""

    queryset = Role.objects.order_by('name')
    serializer_class = RoleSerializer
    required_permissions = {'list': 'members.manage', 'retrieve': 'members.manage'}


class CompanySettingsView(PermissionRequiredMixin, generics.RetrieveAPIView):
    """The company's settings (currency, tax, bond, terms), readable by every staff member."""

    serializer_class = CompanySettingsSerializer
    required_permissions = {'get': None}

    def get_object(self):
        return CompanySettings.load()
