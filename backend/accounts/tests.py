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
