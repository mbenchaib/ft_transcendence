from django.contrib.auth.models import Group, Permission

ROLE_PERMISSIONS = {
    'Boss': ['view_vehicle', 'add_vehicle', 'change_vehicle', 'delete_vehicle'],
    'Employee': ['view_vehicle', 'change_vehicle'],
}


def setup_roles(sender, **kwargs):
    for role, codenames in ROLE_PERMISSIONS.items():
        group, _ = Group.objects.get_or_create(name=role)
        perms = Permission.objects.filter(content_type__app_label='vehicles', codename__in=codenames)
        group.permissions.add(*perms)
