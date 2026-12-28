from io import BytesIO
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.test import override_settings
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from rest_framework.test import APIClient

from apps.clients.models import Client


def make_png_upload():
    image_buffer = BytesIO()
    Image.new("RGB", (1, 1), color="blue").save(image_buffer, format="PNG")
    return SimpleUploadedFile("profile.png", image_buffer.getvalue(), content_type="image/png")


class EmployeeSearchFilterTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.owner = user_model.objects.create_user(
            username="owner",
            email="owner@example.com",
            password="test-password",
            is_staff=True,
        )
        self.other_owner = user_model.objects.create_user(
            username="other-owner",
            email="other-owner@example.com",
            password="test-password",
            is_staff=True,
        )
        self.employee = user_model.objects.create_user(
            username="samira",
            email="samira@example.com",
            password="test-password",
            first_name="Samira",
            last_name="Amrani",
            is_active=True,
            boss=self.owner,
        )
        user_model.objects.create_user(
            username="omar",
            email="omar@example.com",
            password="test-password",
            first_name="Omar",
            last_name="Idrissi",
            is_active=True,
            boss=self.other_owner,
        )
        self.api_client = APIClient()
        self.api_client.force_authenticate(user=self.owner)

    def test_search_matches_employee_fields(self):
        response = self.api_client.get("/api/employees/", {"search": "samira"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual([item["id"] for item in response.data], [self.employee.id])

    def test_filters_match_and_respect_boss(self):
        response = self.api_client.get("/api/employees/", {
            "first_name": "sam",
            "email": "SAMIRA@EXAMPLE.COM",
            "is_active": "true",
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual([item["id"] for item in response.data], [self.employee.id])

    def test_search_never_returns_another_boss_employee(self):
        response = self.api_client.get("/api/employees/", {"search": "omar"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, [])

    def test_owner_can_update_employee_information(self):
        response = self.api_client.patch(
            f"/api/employees/{self.employee.id}/",
            {"first_name": "Nadia", "last_name": "Tazi", "email": "nadia@example.com"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.employee.refresh_from_db()
        self.assertEqual(self.employee.first_name, "Nadia")
        self.assertEqual(self.employee.last_name, "Tazi")
        self.assertEqual(self.employee.email, "nadia@example.com")
        self.assertEqual(response.data["message"], "Employee information updated successfully.")

    def test_owner_can_deactivate_and_activate_employee(self):
        deactivate = self.api_client.patch(
            f"/api/employees/{self.employee.id}/",
            {"is_active": False},
            format="json",
        )

        self.assertEqual(deactivate.status_code, 200)
        self.employee.refresh_from_db()
        self.assertFalse(self.employee.is_active)
        self.assertEqual(deactivate.data["message"], "Employee account deactivated successfully.")

        activate = self.api_client.patch(
            f"/api/employees/{self.employee.id}/",
            {"is_active": True},
            format="json",
        )

        self.assertEqual(activate.status_code, 200)
        self.employee.refresh_from_db()
        self.assertTrue(self.employee.is_active)
        self.assertEqual(activate.data["message"], "Employee account activated successfully.")

    def test_owner_cannot_update_another_boss_employee(self):
        other_employee = get_user_model().objects.get(email="omar@example.com")

        response = self.api_client.patch(
            f"/api/employees/{other_employee.id}/",
            {"first_name": "Changed"},
            format="json",
        )

        self.assertEqual(response.status_code, 404)

    def test_duplicate_employee_email_is_rejected(self):
        other_email = get_user_model().objects.create_user(
            username="other-employee",
            email="other@example.com",
            password="test-password",
            boss=self.owner,
        )

        response = self.api_client.patch(
            f"/api/employees/{self.employee.id}/",
            {"email": other_email.email},
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_duplicate_employee_phone_number_is_rejected(self):
        get_user_model().objects.create_user(
            username="employee-with-phone",
            email="phone@example.com",
            password="test-password",
            number="+212612345678",
            boss=self.owner,
        )

        response = self.api_client.post(
            "/api/employees/",
            {
                "first_name": "Duplicate",
                "last_name": "Phone",
                "email": "duplicate-phone@example.com",
                "password": "test-password",
                "number": "+212612345678",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("number", response.data)

    def test_owner_can_create_employee_with_photo(self):
        with TemporaryDirectory() as media_root, override_settings(MEDIA_ROOT=media_root):
            response = self.api_client.post(
                "/api/employees/",
                {
                    "first_name": "Image",
                    "last_name": "Employee",
                    "email": "photo@example.com",
                    "password": "test-password",
                    "photo": make_png_upload(),
                },
                format="multipart",
            )

            self.assertEqual(response.status_code, 201)
            employee = get_user_model().objects.get(email="photo@example.com")
            self.assertTrue(employee.photo.name.startswith("users/"))

    def test_owner_can_update_employee_photo(self):
        with TemporaryDirectory() as media_root, override_settings(MEDIA_ROOT=media_root):
            response = self.api_client.patch(
                f"/api/employees/{self.employee.id}/",
                {"photo": make_png_upload()},
                format="multipart",
            )

            self.assertEqual(response.status_code, 200)
            self.employee.refresh_from_db()
            self.assertTrue(self.employee.photo.name.startswith("users/"))
            self.assertEqual(response.data["photo"], self.employee.photo.url)

    def test_owner_can_delete_employee(self):
        response = self.api_client.delete(f"/api/employees/{self.employee.id}/")

        self.assertEqual(response.status_code, 204)
        self.assertFalse(get_user_model().objects.filter(pk=self.employee.id).exists())

    def test_owner_cannot_delete_another_boss_employee(self):
        other_employee = get_user_model().objects.get(email="omar@example.com")

        response = self.api_client.delete(f"/api/employees/{other_employee.id}/")

        self.assertEqual(response.status_code, 404)
        self.assertTrue(get_user_model().objects.filter(pk=other_employee.id).exists())


class OwnerAccountTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.owner = user_model.objects.create_user(
            username="owner",
            email="owner@example.com",
            password="test-password",
            first_name="Original",
            is_staff=True,
        )
        self.employee = user_model.objects.create_user(
            username="employee",
            email="employee@example.com",
            password="test-password",
            boss=self.owner,
        )
        self.client_record = Client.objects.create(
            first_name="Client",
            last_name="Record",
            email="client@example.com",
            phone="+212612345678",
            lacart="LC-OWNER-001",
            driver_licence="DL-OWNER-001",
            owner=self.owner,
        )
        self.api_client = APIClient()
        self.api_client.force_authenticate(user=self.owner)

    def test_owner_can_update_own_profile(self):
        response = self.api_client.patch(
            "/api/account/",
            {"first_name": "Updated", "email": "updated@example.com"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.owner.refresh_from_db()
        self.assertEqual(self.owner.first_name, "Updated")
        self.assertEqual(self.owner.email, "updated@example.com")

    def test_owner_can_upload_profile_photo(self):
        with TemporaryDirectory() as media_root, override_settings(MEDIA_ROOT=media_root):
            response = self.api_client.patch(
                "/api/account/",
                {"photo": make_png_upload()},
                format="multipart",
            )

            self.assertEqual(response.status_code, 200)
            self.owner.refresh_from_db()
            self.assertTrue(self.owner.photo.name.startswith("users/"))
            self.assertEqual(response.data["photo"], self.owner.photo.url)

            clear_response = self.api_client.patch(
                "/api/account/", {"photo": None}, format="json"
            )
            self.assertEqual(clear_response.status_code, 200)
            self.owner.refresh_from_db()
            self.assertFalse(self.owner.photo)

    def test_owner_can_get_own_profile(self):
        response = self.api_client.get("/api/account/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, {
            "id": self.owner.id,
            "first_name": "Original",
            "last_name": "",
            "email": "owner@example.com",
            "number": None,
            "photo": None,
            "is_active": True
        })

    def test_owner_cannot_use_another_users_email(self):
        response = self.api_client.patch(
            "/api/account/",
            {"email": self.employee.email},
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_employee_can_get_and_update_own_profile(self):
        self.api_client.force_authenticate(user=self.employee)

        get_response = self.api_client.get("/api/account/")
        self.assertEqual(get_response.status_code, 200)
        self.assertEqual(get_response.data["id"], self.employee.id)

        patch_response = self.api_client.patch(
            "/api/account/", {"first_name": "Changed"}, format="json"
        )
        self.assertEqual(patch_response.status_code, 200)
        self.employee.refresh_from_db()
        self.assertEqual(self.employee.first_name, "Changed")

    def test_employee_cannot_delete_account(self):
        self.api_client.force_authenticate(user=self.employee)

        response = self.api_client.delete("/api/account/")

        self.assertEqual(response.status_code, 403)
        self.assertTrue(get_user_model().objects.filter(pk=self.employee.pk).exists())

    def test_owner_delete_removes_account_and_cascaded_records(self):
        response = self.api_client.delete("/api/account/")

        self.assertEqual(response.status_code, 204)
        self.assertFalse(get_user_model().objects.filter(pk=self.owner.pk).exists())
        self.assertFalse(get_user_model().objects.filter(pk=self.employee.pk).exists())
        self.assertFalse(Client.objects.filter(pk=self.client_record.pk).exists())
