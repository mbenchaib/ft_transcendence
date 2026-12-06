from rest_framework.permissions import BasePermission

from .roles import PERMISSIONS


# every code the user has, or None if the user has no access at all (inactive, or no role)
def permission_codes(user):
    if not user.is_authenticated or not user.is_active:
        return None
    if user.is_superuser:
        return set(PERMISSIONS)
    if user.role_id is None:
        return None
    return set(user.role.permissions)


# `required_permissions` for a ModelViewSet: reading needs `view_code`, writing needs `manage_code`
def crud_permissions(view_code, manage_code):
    return {
        'list': view_code, 'retrieve': view_code,
        'create': manage_code, 'update': manage_code, 'partial_update': manage_code, 'destroy': manage_code,
    }


# true if the user's role grants `code`. Superusers (created at setup) have every code
def has_permission_code(user, code):
    if not user.is_authenticated or not user.is_active:
        return False
    if user.is_superuser:
        return True
    return user.role_id is not None and code in user.role.permissions


# check the permission code the view requires for the current action
class HasActionPermission(BasePermission):
    message = 'Your role does not allow this action.'

    def has_permission(self, request, view):
        user = request.user
        if not user.is_authenticated:
            return False
        action = getattr(view, 'action', None) or request.method.lower()
        if action not in view.required_permissions:
            return False
        code = view.required_permissions[action]
        if code is None:
            return user.is_superuser or user.role_id is not None
        return has_permission_code(user, code)
