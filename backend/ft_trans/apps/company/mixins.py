from django.core.exceptions import ImproperlyConfigured

from .permissions import HasActionPermission


# check the user's role for every action of a DRF view
class PermissionRequiredMixin:
    required_permissions = None

    def get_permissions(self):
        if self.required_permissions is None:
            raise ImproperlyConfigured(f'{type(self).__name__} must declare required_permissions.')
        # appended, not a class attribute, so a view's own permission classes cannot drop it
        return [*super().get_permissions(), HasActionPermission()]
