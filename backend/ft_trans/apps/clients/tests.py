from io import StringIO
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Client


class ClientListSearchFilterTests(TestCase):
	def setUp(self):
		user_model = get_user_model()
		self.owner = user_model.objects.create_user(
			username="owner",
			email="owner@example.com",
			password="test-password",
			is_staff=True,
		)
		other_owner = user_model.objects.create_user(
			username="other-owner",
			email="other-owner@example.com",
			password="test-password",
			is_staff=True,
		)
		self.client_record = Client.objects.create(
			first_name="Samira",
			last_name="Amrani",
			email="samira@example.com",
			phone="+212612345678",
			lacart="lc 123456",
			passport="p 1234567",
			driver_licence="dl 987654",
			owner=self.owner,
		)
		Client.objects.create(
			first_name="Omar",
			last_name="Idrissi",
			email="omar@example.com",
			phone="+212612345679",
			passport="P7654321",
			driver_licence="DL123456",
			owner=other_owner,
		)
		self.api_client = APIClient()
		self.api_client.force_authenticate(user=self.owner)

	def test_search_matches_client_fields(self):
		response = self.api_client.get("/api/clients/", {"search": "samira"})

		self.assertEqual(response.status_code, 200)
		self.assertEqual([item["id"] for item in response.data], [self.client_record.id])

	def test_identifier_filters_normalize_values_and_respect_owner(self):
		response = self.api_client.get("/api/clients/", {"lacart": " lc 123456 "})

		self.assertEqual(response.status_code, 200)
		self.assertEqual([item["id"] for item in response.data], [self.client_record.id])

		other_owner_response = self.api_client.get("/api/clients/", {"passport": "P7654321"})
		self.assertEqual(other_owner_response.status_code, 200)
		self.assertEqual(other_owner_response.data, [])

	def test_list_filters_do_not_change_detail_lookup(self):
		response = self.api_client.get(
			f"/api/clients/{self.client_record.id}/",
			{"search": "not-a-match"},
		)

		self.assertEqual(response.status_code, 200)
		self.assertEqual(response.data["id"], self.client_record.id)

	@patch("apps.clients.management.commands.seed_demo_business.getpass")
	def test_seed_demo_business_creates_owner_employees_and_clients_idempotently(self, mock_getpass):
		mock_getpass.side_effect = ["Local-test-only-password-901!", "Local-test-only-password-901!"]
		output = StringIO()
		call_command("seed_demo_business", owner_email="demo-owner@example.com", stdout=output)
		call_command("seed_demo_business", owner_email="demo-owner@example.com", stdout=output)

		self.assertEqual(
			Client.objects.filter(
				owner__email="demo-owner@example.com",
				email__endswith="@example.test",
			).count(),
			10,
		)
		self.assertEqual(
			get_user_model().objects.filter(boss__email="demo-owner@example.com").count(),
			3,
		)
