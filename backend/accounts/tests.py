from django.test import TestCase
from django.db import IntegrityError, transaction

from .models import User, Profile

from django.core.cache import cache
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from datetime import timedelta

from rest_framework_simplejwt.tokens import (
    AccessToken,
    RefreshToken,
)

from rest_framework_simplejwt.token_blacklist.models import (
    BlacklistedToken,
)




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





class JWTAuthenticationTests(APITestCase):

    def setUp(self):

        cache.clear()

        self.user = User.objects.create_user(
            email="jwtuser@example.com",
            password="SecureJWT@4821",
            first_name="Test",
            last_name="User",
        )

        self.login_url = reverse("login")

        self.refresh_url = reverse("token_refresh")

        self.logout_url = reverse("logout")

        self.me_url = reverse("current_user")

        self.credentials = {
            "email": "jwtuser@example.com",
            "password": "SecureJWT@4821",
        }

    def tearDown(self):
        cache.clear()

    def login_user(self):

        response = self.client.post(
            self.login_url,
            self.credentials,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        return response.data

    def authenticate(self, access_token):

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {access_token}"
        )

    def test_successful_login(self):

        response = self.login_user()

        self.assertIn("access", response)

        self.assertIn("refresh", response)

        self.assertEqual(
            response["user"]["email"],
            self.user.email
        )

        self.assertNotIn(
            "password",
            response["user"]
        )

    def test_login_with_wrong_password(self):

        self.credentials["password"] = "wrong-password"

        response = self.client.post(
            self.login_url,
            self.credentials,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_login_email_case_insensitive(self):

        self.credentials["email"] = (
            "JWTUSER@EXAMPLE.COM"
        )

        response = self.login_user()

        self.assertIn("access", response)

    def test_inactive_user_cannot_login(self):

        self.user.is_active = False

        self.user.save(update_fields=["is_active"])

        response = self.client.post(
            self.login_url,
            self.credentials,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_protected_endpoint_without_token(self):

        response = self.client.get(self.me_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_protected_endpoint_with_access_token(self):

        tokens = self.login_user()

        self.authenticate(tokens["access"])

        response = self.client.get(self.me_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["email"],
            self.user.email
        )

    def test_invalid_access_token(self):

        self.authenticate("invalid-token")

        response = self.client.get(self.me_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_expired_access_token(self):

        token = AccessToken.for_user(self.user)

        token.set_exp(
            lifetime=timedelta(seconds=-1)
        )

        self.authenticate(str(token))

        response = self.client.get(self.me_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_refresh_token_cannot_access_protected_api(self):

        tokens = self.login_user()

        self.authenticate(tokens["refresh"])

        response = self.client.get(self.me_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_refresh_access_token(self):

        tokens = self.login_user()

        response = self.client.post(
            self.refresh_url,
            {"refresh": tokens["refresh"]},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertIn("access", response.data)

        self.assertIn("refresh", response.data)

        self.assertNotEqual(
            tokens["refresh"],
            response.data["refresh"]
        )

    def test_rotated_refresh_token_is_blacklisted(self):

        tokens = self.login_user()

        old_refresh = tokens["refresh"]

        response = self.client.post(
            self.refresh_url,
            {"refresh": old_refresh},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        response = self.client.post(
            self.refresh_url,
            {"refresh": old_refresh},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_successful_logout(self):

        tokens = self.login_user()

        refresh = RefreshToken(tokens["refresh"])

        jti = refresh["jti"]

        self.authenticate(tokens["access"])

        response = self.client.post(
            self.logout_url,
            {"refresh": tokens["refresh"]},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertTrue(
            BlacklistedToken.objects.filter(
                token__jti=jti
            ).exists()
        )

    def test_refresh_after_logout_fails(self):

        tokens = self.login_user()

        self.authenticate(tokens["access"])

        response = self.client.post(
            self.logout_url,
            {"refresh": tokens["refresh"]},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.client.credentials()

        response = self.client.post(
            self.refresh_url,
            {"refresh": tokens["refresh"]},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_logout_without_authentication(self):

        tokens = self.login_user()

        response = self.client.post(
            self.logout_url,
            {"refresh": tokens["refresh"]},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_cannot_blacklist_another_users_token(self):

        another_user = User.objects.create_user(
            email="another@example.com",
            password="AnotherSecure@4821"
        )

        another_refresh = RefreshToken.for_user(
            another_user
        )

        tokens = self.login_user()

        self.authenticate(tokens["access"])

        response = self.client.post(
            self.logout_url,
            {"refresh": str(another_refresh)},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertFalse(
            BlacklistedToken.objects.filter(
                token__jti=another_refresh["jti"]
            ).exists()
        )

    def test_access_token_remains_valid_after_logout(self):

        tokens = self.login_user()

        self.authenticate(tokens["access"])

        response = self.client.post(
            self.logout_url,
            {"refresh": tokens["refresh"]},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        response = self.client.get(self.me_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_login_throttling(self):

        for _ in range(10):

            response = self.client.post(
                self.login_url,
                {},
                format="json"
            )

            self.assertEqual(
                response.status_code,
                status.HTTP_400_BAD_REQUEST
            )

        response = self.client.post(
            self.login_url,
            {},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_429_TOO_MANY_REQUESTS
        )



class UserProfileAPITests(APITestCase):

    def setUp(self):

        cache.clear()

        self.user = User.objects.create_user(
            email="profile@example.com",
            password="ProfileSecure@4821",
            first_name="Test",
            last_name="User",
        )

        self.profile_url = reverse("user_profile")

        self.access_token = str(
            RefreshToken.for_user(self.user).access_token
        )

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {self.access_token}"
        )

    def tearDown(self):

        cache.clear()

    def test_get_profile_successfully(self):

        response = self.client.get(self.profile_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["email"],
            self.user.email
        )

        self.assertIn("profile", response.data)

        self.assertIn(
            "skills",
            response.data["profile"]
        )

    def test_get_profile_without_authentication(self):

        self.client.credentials()

        response = self.client.get(self.profile_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_patch_without_authentication(self):

        self.client.credentials()

        response = self.client.patch(
            self.profile_url,
            {"first_name": "Updated"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_update_user_name(self):

        response = self.client.patch(
            self.profile_url,
            {
                "first_name": "Updated",
                "last_name": "Name"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.user.refresh_from_db()

        self.assertEqual(
            self.user.first_name,
            "Updated"
        )

        self.assertEqual(
            self.user.last_name,
            "Name"
        )

    def test_update_nested_profile(self):

        response = self.client.patch(
            self.profile_url,
            {
                "profile": {
                    "location": "Bengaluru",
                    "skills": "Python, Django, SQL",
                    "experience_years": 1,
                    "target_role": "Backend Developer"
                }
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        profile = Profile.objects.get(user=self.user)

        self.assertEqual(
            profile.location,
            "Bengaluru"
        )

        self.assertEqual(
            profile.skills,
            "Python, Django, SQL"
        )

        self.assertEqual(
            profile.experience_years,
            1
        )

        self.assertEqual(
            profile.target_role,
            "Backend Developer"
        )

    def test_partial_update_preserves_other_fields(self):

        profile = self.user.profile

        profile.location = "Bengaluru"

        profile.skills = "Python, Django"

        profile.save()

        response = self.client.patch(
            self.profile_url,
            {
                "profile": {
                    "location": "Hyderabad"
                }
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        profile.refresh_from_db()

        self.assertEqual(
            profile.location,
            "Hyderabad"
        )

        self.assertEqual(
            profile.skills,
            "Python, Django"
        )

    def test_invalid_phone_number(self):

        response = self.client.patch(
            self.profile_url,
            {
                "profile": {
                    "phone_number": "invalid-phone"
                }
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn(
            "phone_number",
            response.data["profile"]
        )

    def test_phone_number_normalization(self):

        response = self.client.patch(
            self.profile_url,
            {
                "profile": {
                    "phone_number": "+91 98765 43210"
                }
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        profile = Profile.objects.get(user=self.user)

        self.assertEqual(
            profile.phone_number,
            "+919876543210"
        )

    def test_negative_experience_rejected(self):

        response = self.client.patch(
            self.profile_url,
            {
                "profile": {
                    "experience_years": -1
                }
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_excessive_experience_rejected(self):

        response = self.client.patch(
            self.profile_url,
            {
                "profile": {
                    "experience_years": 100
                }
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_invalid_linkedin_url(self):

        response = self.client.patch(
            self.profile_url,
            {
                "profile": {
                    "linkedin_url":
                        "https://linkedin.com.example.org/user"
                }
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_invalid_github_url(self):

        response = self.client.patch(
            self.profile_url,
            {
                "profile": {
                    "github_url":
                        "https://example.com/user"
                }
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_valid_social_urls(self):

        response = self.client.patch(
            self.profile_url,
            {
                "profile": {
                    "github_url":
                        "https://github.com/example",

                    "linkedin_url":
                        "https://www.linkedin.com/in/example"
                }
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        profile = Profile.objects.get(user=self.user)

        self.assertEqual(
            profile.github_url,
            "https://github.com/example"
        )

        self.assertEqual(
            profile.linkedin_url,
            "https://www.linkedin.com/in/example"
        )

    def test_restricted_fields_cannot_be_modified(self):

        original_id = self.user.id

        original_email = self.user.email

        original_password = self.user.password

        response = self.client.patch(
            self.profile_url,
            {
                "id": 99999,
                "email": "changed@example.com",
                "is_staff": True,
                "is_superuser": True,
                "password": "NewPassword123!"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.user.refresh_from_db()

        self.assertEqual(
            self.user.id,
            original_id
        )

        self.assertEqual(
            self.user.email,
            original_email
        )

        self.assertEqual(
            self.user.password,
            original_password
        )

        self.assertFalse(self.user.is_staff)

        self.assertFalse(self.user.is_superuser)

    def test_user_cannot_modify_another_users_profile(self):

        another_user = User.objects.create_user(
            email="anotherprofile@example.com",
            password="AnotherSecure@4821"
        )

        another_profile = another_user.profile

        another_profile.location = "Mumbai"

        another_profile.save()

        response = self.client.patch(
            self.profile_url,
            {
                "id": another_user.id,
                "profile": {
                    "user": another_user.id,
                    "location": "Bengaluru"
                }
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        another_profile.refresh_from_db()

        self.assertEqual(
            another_profile.location,
            "Mumbai"
        )

        own_profile = Profile.objects.get(
            user=self.user
        )

        self.assertEqual(
            own_profile.location,
            "Bengaluru"
        )

    def test_invalid_nested_data_does_not_update_user(self):

        response = self.client.patch(
            self.profile_url,
            {
                "first_name": "Changed",
                "profile": {
                    "experience_years": -10
                }
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.user.refresh_from_db()

        self.assertEqual(
            self.user.first_name,
            "Test"
        )

    def test_sensitive_fields_not_exposed(self):

        response = self.client.get(self.profile_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertNotIn("password", response.data)

        self.assertNotIn("is_staff", response.data)

        self.assertNotIn("is_superuser", response.data)

