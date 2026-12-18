from django.test import TestCase
from django.db import IntegrityError, transaction

from .models import User, Profile

class UserModelTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            email="test@example.com",
            password="TestPassword123!"
        )

    def test_create_user(self):

        self.assertEqual(
            self.user.email,
            "test@example.com"
        )

        self.assertTrue(
            self.user.check_password(
                "TestPassword123!"
            )
        )

        self.assertFalse(self.user.is_staff)

        self.assertFalse(self.user.is_superuser)

    def test_password_is_hashed(self):

        self.assertNotEqual(
            self.user.password,
            "TestPassword123!"
        )

    def test_profile_created_automatically(self):

        self.assertTrue(
            Profile.objects.filter(
                user=self.user
            ).exists()
        )

    def test_email_is_required(self):

        with self.assertRaises(ValueError):

            User.objects.create_user(
                email="",
                password="TestPassword123!"
            )

    def test_duplicate_email(self):

        with self.assertRaises(IntegrityError):

            with transaction.atomic():

                User.objects.create_user(
                    email="test@example.com",
                    password="AnotherPassword123!"
                )

    def test_create_superuser(self):

        admin = User.objects.create_superuser(
            email="admin@example.com",
            password="AdminPassword123!"
        )

        self.assertTrue(admin.is_staff)

        self.assertTrue(admin.is_superuser)

    def test_profile_deleted_with_user(self):

        user_id = self.user.id

        self.user.delete()

        self.assertFalse(
            Profile.objects.filter(
                user_id=user_id
            ).exists()
        )


from django.core.cache import cache
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase


class RegistrationAPITests(APITestCase):

    def setUp(self):

        cache.clear()

        self.url = reverse("register")

        self.valid_data = {
            "email": "newuser@example.com",
            "first_name": "John",
            "last_name": "Doe",
            "password": "SecureCareer@4821",
            "confirm_password": "SecureCareer@4821",
        }

    def tearDown(self):
        cache.clear()

    def test_successful_registration(self):

        response = self.client.post(
            self.url,
            self.valid_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertTrue(
            User.objects.filter(
                email="newuser@example.com"
            ).exists()
        )

    def test_duplicate_email_registration(self):

        User.objects.create_user(
            email="newuser@example.com",
            password="AnotherPassword@123"
        )

        response = self.client.post(
            self.url,
            self.valid_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("email", response.data)

    def test_password_mismatch(self):

        self.valid_data["confirm_password"] = (
            "DifferentPassword@123"
        )

        response = self.client.post(
            self.url,
            self.valid_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn(
            "confirm_password",
            response.data
        )

    def test_weak_password(self):

        self.valid_data["password"] = "123"
        self.valid_data["confirm_password"] = "123"

        response = self.client.post(
            self.url,
            self.valid_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("password", response.data)

    def test_invalid_email(self):

        self.valid_data["email"] = "invalid-email"

        response = self.client.post(
            self.url,
            self.valid_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("email", response.data)

    def test_password_not_exposed(self):

        response = self.client.post(
            self.url,
            self.valid_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        user_data = response.data["user"]

        self.assertNotIn("password", user_data)

        self.assertNotIn(
            "confirm_password",
            user_data
        )

    def test_password_is_hashed(self):

        response = self.client.post(
            self.url,
            self.valid_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        user = User.objects.get(
            email=self.valid_data["email"]
        )

        self.assertNotEqual(
            user.password,
            self.valid_data["password"]
        )

        self.assertTrue(
            user.check_password(
                self.valid_data["password"]
            )
        )

    def test_profile_created_after_registration(self):

        response = self.client.post(
            self.url,
            self.valid_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        user = User.objects.get(
            email=self.valid_data["email"]
        )

        self.assertTrue(
            Profile.objects.filter(user=user).exists()
        )

    def test_email_case_insensitive_duplicate(self):

        User.objects.create_user(
            email="newuser@example.com",
            password="AnotherPassword@123"
        )

        self.valid_data["email"] = "NEWUSER@EXAMPLE.COM"

        response = self.client.post(
            self.url,
            self.valid_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("email", response.data)

    def test_privilege_escalation_prevented(self):

        self.valid_data["is_staff"] = True
        self.valid_data["is_superuser"] = True

        response = self.client.post(
            self.url,
            self.valid_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        user = User.objects.get(
            email=self.valid_data["email"]
        )

        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_missing_required_field(self):

        self.valid_data.pop("email")

        response = self.client.post(
            self.url,
            self.valid_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("email", response.data)

    def test_registration_rejects_get(self):

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED
        )

    def test_registration_throttling(self):

        for _ in range(10):

            response = self.client.post(
                self.url,
                {},
                format="json"
            )

            self.assertEqual(
                response.status_code,
                status.HTTP_400_BAD_REQUEST
            )

        response = self.client.post(
            self.url,
            {},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_429_TOO_MANY_REQUESTS
        )

