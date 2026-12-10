from django.apps import AppConfig
from django.db.models.signals import post_migrate


class VehiclesConfig(AppConfig):
    name = 'apps.vehicles'

    def ready(self):
        from .roles import setup_roles
        post_migrate.connect(setup_roles, sender=self)
