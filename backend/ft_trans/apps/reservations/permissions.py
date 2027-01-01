from apps.vehicles.permissions import ModelPermissions


class ChangePermissions(ModelPermissions):
    perms_map = {
        **ModelPermissions.perms_map,
        'POST': ['%(app_label)s.change_%(model_name)s'],
    }
