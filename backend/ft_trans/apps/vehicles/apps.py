from django.apps import AppConfig
from django.db.models.signals import post_delete, post_migrate


class VehiclesConfig(AppConfig):
    name = 'apps.vehicles'

    def ready(self):
        from .models import VehicleDocument, delete_document_file
        from .roles import setup_roles
        post_migrate.connect(setup_roles, sender=self)
        post_delete.connect(delete_document_file, sender=VehicleDocument)
