from rest_framework.permissions import DjangoModelPermissions


class ModelPermissions(DjangoModelPermissions):
    perms_map = {
        **DjangoModelPermissions.perms_map,
        'GET': ['%(app_label)s.view_%(model_name)s'],
        'HEAD': ['%(app_label)s.view_%(model_name)s'],
    }


# documents follow their car: read them with view_vehicle, upload or delete them with change_vehicle
class VehicleDocumentPermissions(DjangoModelPermissions):
    perms_map = {
        'GET': ['vehicles.view_vehicle'],
        'HEAD': ['vehicles.view_vehicle'],
        'OPTIONS': [],
        'POST': ['vehicles.change_vehicle'],
        'DELETE': ['vehicles.change_vehicle'],
    }
