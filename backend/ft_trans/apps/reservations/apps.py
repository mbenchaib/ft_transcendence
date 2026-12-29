from django.apps import AppConfig
from django.db.models.signals import post_migrate


class ReservationsConfig(AppConfig):
    name = 'apps.reservations'

    def ready(self):
        from .roles import setup_roles
        post_migrate.connect(setup_roles, sender=self)
