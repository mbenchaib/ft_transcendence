from types import SimpleNamespace

from django.contrib.auth import get_user_model
from django.core.exceptions import ImproperlyConfigured, ValidationError
from django.db import IntegrityError
from django.db.models import RestrictedError
from django.urls import reverse
from rest_framework import viewsets
from rest_framework.request import Request
from rest_framework.test import APIRequestFactory, APITestCase, force_authenticate

from .mixins import PermissionRequiredMixin
from .models import CompanySettings, Role
from .permissions import HasActionPermission
from .roles import DEFAULT_ROLES, PERMISSIONS

User = get_user_model()


def make_user(name, role_key=None, **extra):
    role = Role.objects.get(key=role_key) if role_key else None
    return User.objects.create_user(
        username=name, email=f'{name}@example.com', password='unused', role=role, **extra
    )


class DefaultsTests(APITestCase):
    def test_default_roles_exist(self):
        self.assertEqual(set(Role.objects.values_list('key', flat=True)), set(DEFAULT_ROLES))
        self.assertEqual(set(Role.objects.get(key='admin').permissions), set(PERMISSIONS))

    def test_role_rejects_unknown_permission_codes(self):
        with self.assertRaises(ValidationError):
            Role(name='Odd', permissions=['vehicle.fly']).full_clean()

    def test_role_in_use_cannot_be_deleted(self):
        make_user('gina', 'agent')
        with self.assertRaises(RestrictedError):
            Role.objects.get(key='agent').delete()

    def test_only_one_company_settings_row(self):
        self.assertEqual(CompanySettings.load().pk, 1)
        with self.assertRaises(IntegrityError):
            CompanySettings.objects.create(id=2)


class ActionPermissionTests(APITestCase):
    """Each action needs the permission code its view declares; undeclared actions are denied."""

    REQUIRED = {'list': 'reservation.view', 'export': 'report.export', 'anyone': None}

    def check(self, user, action):
        request = APIRequestFactory().get('/')
        force_authenticate(request, user)
        view = SimpleNamespace(action=action, required_permissions=self.REQUIRED)
        return HasActionPermission().has_permission(Request(request), view)

    def test_role_with_the_code_is_allowed(self):
        self.assertTrue(self.check(make_user('acc', 'accountant'), 'export'))

    def test_role_without_the_code_is_denied(self):
        self.assertFalse(self.check(make_user('agent', 'agent'), 'export'))

    def test_none_means_any_user_with_a_role(self):
        self.assertTrue(self.check(make_user('agent', 'agent'), 'anyone'))

    def test_user_without_role_is_denied_everything(self):
        newcomer = make_user('new')
        self.assertFalse(self.check(newcomer, 'anyone'))
        self.assertFalse(self.check(newcomer, 'list'))

    def test_superuser_has_every_code(self):
        self.assertTrue(self.check(make_user('root', is_superuser=True), 'export'))

    def test_deactivated_user_is_denied(self):
        self.assertFalse(self.check(make_user('gone', 'admin', is_active=False), 'export'))

    def test_undeclared_action_is_denied(self):
        self.assertFalse(self.check(make_user('boss', 'admin'), 'destroy'))

    def test_view_must_declare_its_permissions(self):
        class Forgetful(PermissionRequiredMixin, viewsets.ReadOnlyModelViewSet):
            queryset = Role.objects.all()

        with self.assertRaises(ImproperlyConfigured):
            Forgetful().get_permissions()


class EndpointTests(APITestCase):
    def test_anonymous_is_rejected(self):
        self.assertEqual(self.client.get(reverse('role-list')).status_code, 403)
        self.assertEqual(self.client.get(reverse('company-settings')).status_code, 403)

    def test_roles_need_members_manage(self):
        self.client.force_authenticate(make_user('agent', 'agent'))
        self.assertEqual(self.client.get(reverse('role-list')).status_code, 403)
        self.client.force_authenticate(make_user('boss', 'admin'))
        response = self.client.get(reverse('role-list'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], len(DEFAULT_ROLES))

    def test_settings_readable_by_any_role_but_not_without_one(self):
        self.client.force_authenticate(make_user('ro', 'read_only'))
        self.assertEqual(self.client.get(reverse('company-settings')).status_code, 200)
        self.client.force_authenticate(make_user('new'))
        self.assertEqual(self.client.get(reverse('company-settings')).status_code, 403)
