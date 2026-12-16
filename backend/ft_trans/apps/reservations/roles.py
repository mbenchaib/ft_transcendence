from django.contrib.auth.models import Group, Permission

ROLE_PERMISSIONS = {
    'Boss': ['view_reservation', 'add_reservation', 'change_reservation', 'delete_reservation'],
    'Employee': ['view_reservation', 'add_reservation', 'change_reservation'],
}


def setup_roles(sender, **kwargs):
    for role, codenames in ROLE_PERMISSIONS.items():
        group, _ = Group.objects.get_or_create(name=role)
        perms = Permission.objects.filter(content_type__app_label='reservations', codename__in=codenames)
        group.permissions.add(*perms)
