from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase

from apps.company.models import Role

from . import search
from .search import match_all_terms

User = get_user_model()


def make_user(name, role_key=None):
    role = Role.objects.get(key=role_key) if role_key else None
    return User.objects.create_user(username=name, email=f'{name}@example.com', password='unused', role=role)


# a test section over roles, so the search can be tested before fleet and owners exist
def search_roles(query):
    return match_all_terms(Role.objects.order_by('name'), ['name', 'key'], query)


def describe_role(role):
    return {'id': role.pk, 'label': role.name, 'detail': role.key}


class GlobalSearchTests(APITestCase):
    def setUp(self):
        self.saved = dict(search._sections)
        search.register('roles', 'members.manage', search_roles, describe_role)
        self.addCleanup(self.restore_sections)

    def restore_sections(self):
        search._sections.clear()
        search._sections.update(self.saved)

    def search(self, user, **params):
        self.client.force_authenticate(user)
        return self.client.get(reverse('search'), params)

    def test_sections_follow_permissions(self):
        admin = self.search(make_user('boss', 'admin'), q='agent')  # admin has members.manage
        self.assertEqual(admin.status_code, 200)
        self.assertEqual([r['label'] for r in admin.data['roles']['results']], ['Agent'])

        agent = self.search(make_user('agent', 'agent'), q='agent')  # no members.manage
        self.assertEqual(agent.status_code, 200)
        self.assertNotIn('roles', agent.data)

    def test_every_word_must_match(self):
        response = self.search(make_user('boss', 'admin'), q='fleet manager')
        self.assertEqual([r['label'] for r in response.data['roles']['results']], ['Fleet manager'])
        self.assertEqual(self.search(make_user('boss2', 'admin'), q='fleet agent').data['roles']['results'], [])

    def test_limit_and_has_more(self):
        response = self.search(make_user('boss', 'admin'), q='a', limit=1)  # too short
        self.assertEqual(response.status_code, 400)
        response = self.search(make_user('boss2', 'admin'), q='an', limit=1)  # Accountant, Agent
        self.assertEqual(len(response.data['roles']['results']), 1)
        self.assertTrue(response.data['roles']['has_more'])

    def test_access(self):
        self.assertEqual(self.search(make_user('new'), q='agent').status_code, 403)


class ListTests(APITestCase):
    def setUp(self):
        self.client.force_authenticate(make_user('boss', 'admin'))

    def test_page_size_is_capped_at_100(self):
        body = self.client.get(reverse('role-list'), {'page_size': 2}).json()
        self.assertEqual((body['count'], len(body['results'])), (6, 2))
        self.assertIsNotNone(body['next'])
        self.assertEqual(len(self.client.get(reverse('role-list'), {'page_size': 500}).json()['results']), 6)

    def test_sorting_is_off_when_the_view_declares_no_fields(self):
        response = self.client.get(reverse('role-list'), {'ordering': 'name'})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['error'], 'ordering: Unknown field(s): name. Allowed: none.')


class ErrorFormatTests(APITestCase):
    def test_errors_have_an_error_message_like_the_auth_views(self):
        self.assertEqual(self.client.get(reverse('search'), {'q': 'x'}).json()['error'],
                         'Authentication credentials were not provided.')
        self.client.force_login(make_user('agent', 'agent'))
        body = self.client.get(reverse('search'), {'q': 'x'}).json()
        self.assertEqual(body['error'], 'q: Ensure this field has at least 2 characters.')
        self.assertIn('q', body)
        self.assertEqual(self.client.get(reverse('role-list')).json()['error'],
                         'Your role does not allow this action.')
