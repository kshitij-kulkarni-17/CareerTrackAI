
from types import SimpleNamespace

from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from .models import JobApplication
from .permissions import IsOwner


User = get_user_model()


class JobApplicationViewSetTests(APITestCase):

    @classmethod
    def setUpTestData(cls):

        cls.user = User.objects.create_user(
            email="viewset@example.com",
            password="ViewsetSecure@4821"
        )

        cls.other_user = User.objects.create_user(
            email="other_viewset@example.com",
            password="OtherSecure@4821"
        )

        cls.applied_job = (
            JobApplication.objects.create(
                user=cls.user,
                company_name="Infosys",
                job_title="Python Developer",
                status="applied"
            )
        )

        cls.interview_job = (
            JobApplication.objects.create(
                user=cls.user,
                company_name="TCS",
                job_title="Backend Developer",
                status="interview"
            )
        )

        cls.saved_job = (
            JobApplication.objects.create(
                user=cls.user,
                company_name="Accenture",
                job_title="Django Developer",
                status="saved"
            )
        )

        cls.rejected_job = (
            JobApplication.objects.create(
                user=cls.user,
                company_name="Wipro",
                job_title="Software Engineer",
                status="rejected"
            )
        )

        cls.other_job = (
            JobApplication.objects.create(
                user=cls.other_user,
                company_name="Other Company",
                job_title="Software Developer",
                status="offer"
            )
        )

    def setUp(self):

        self.list_url = reverse(
            "jobs:job-list"
        )

        self.summary_url = reverse(
            "jobs:job-summary"
        )

        self.active_url = reverse(
            "jobs:job-active"
        )

        self.status_url = reverse(
            "jobs:job-update-status",
            kwargs={"pk": self.applied_job.pk}
        )

        self.other_status_url = reverse(
            "jobs:job-update-status",
            kwargs={"pk": self.other_job.pk}
        )

        self.authenticate(self.user)

    def authenticate(self, user):

        token = str(
            RefreshToken.for_user(
                user
            ).access_token
        )

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )

    def get_results(self, response):

        if isinstance(response.data, dict):

            return response.data["results"]

        return response.data

    # ----------------------------------
    # ROUTER TESTS
    # ----------------------------------

    def test_router_list_url(self):

        self.assertEqual(
            self.list_url,
            "/api/jobs/"
        )

    def test_router_detail_url(self):

        url = reverse(
            "jobs:job-detail",
            kwargs={"pk": self.applied_job.pk}
        )

        self.assertEqual(
            url,
            f"/api/jobs/{self.applied_job.pk}/"
        )

    def test_router_custom_action_urls(self):

        self.assertEqual(
            self.summary_url,
            "/api/jobs/summary/"
        )

        self.assertEqual(
            self.active_url,
            "/api/jobs/active/"
        )

        self.assertEqual(
            self.status_url,
            (
                f"/api/jobs/{self.applied_job.pk}/"
                "update-status/"
            )
        )

    # ----------------------------------
    # SUMMARY ACTION TESTS
    # ----------------------------------

    def test_summary_returns_correct_counts(self):

        response = self.client.get(
            self.summary_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        expected = {
            "total": 4,
            "saved": 1,
            "applied": 1,
            "shortlisted": 0,
            "interview": 1,
            "offer": 0,
            "accepted": 0,
            "rejected": 1,
            "withdrawn": 0,
        }

        self.assertEqual(
            response.data,
            expected
        )

    def test_summary_excludes_other_users_jobs(self):

        response = self.client.get(
            self.summary_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["total"],
            4
        )

        self.assertEqual(
            response.data["offer"],
            0
        )

    def test_summary_empty_account(self):

        empty_user = User.objects.create_user(
            email="empty_viewset@example.com",
            password="EmptySecure@4821"
        )

        self.authenticate(empty_user)

        response = self.client.get(
            self.summary_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["total"],
            0
        )

        self.assertTrue(
            all(
                value == 0
                for value in response.data.values()
            )
        )

    def test_summary_rejects_post(self):

        response = self.client.post(
            self.summary_url,
            {},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED
        )

    # ----------------------------------
    # ACTIVE APPLICATION TESTS
    # ----------------------------------

    def test_active_returns_correct_applications(self):

        response = self.client.get(
            self.active_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        jobs = self.get_results(response)

        job_ids = {
            job["id"] for job in jobs
        }

        self.assertEqual(
            job_ids,
            {
                self.applied_job.pk,
                self.interview_job.pk
            }
        )

    def test_active_excludes_closed_and_saved_jobs(self):

        response = self.client.get(
            self.active_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        job_ids = {
            job["id"]
            for job in self.get_results(response)
        }

        self.assertNotIn(
            self.saved_job.pk,
            job_ids
        )

        self.assertNotIn(
            self.rejected_job.pk,
            job_ids
        )

    def test_active_excludes_other_users_jobs(self):

        response = self.client.get(
            self.active_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        job_ids = {
            job["id"]
            for job in self.get_results(response)
        }

        self.assertNotIn(
            self.other_job.pk,
            job_ids
        )

    def test_active_empty_account(self):

        empty_user = User.objects.create_user(
            email="empty_active@example.com",
            password="EmptySecure@4821"
        )

        self.authenticate(empty_user)

        response = self.client.get(
            self.active_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            len(self.get_results(response)),
            0
        )

    # ----------------------------------
    # STATUS UPDATE TESTS
    # ----------------------------------

    def test_update_status_successfully(self):

        response = self.client.patch(
            self.status_url,
            {"status": "interview"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.applied_job.refresh_from_db()

        self.assertEqual(
            self.applied_job.status,
            "interview"
        )

        self.assertEqual(
            response.data["status_display"],
            "Interview"
        )

    def test_update_status_rejects_invalid_choice(self):

        response = self.client.patch(
            self.status_url,
            {"status": "invalid_status"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn(
            "status",
            response.data
        )

        self.applied_job.refresh_from_db()

        self.assertEqual(
            self.applied_job.status,
            "applied"
        )

    def test_update_status_requires_status(self):

        response = self.client.patch(
            self.status_url,
            {},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn(
            "status",
            response.data
        )

    def test_update_status_cannot_modify_company(self):

        response = self.client.patch(
            self.status_url,
            {
                "status": "offer",
                "company_name": "Changed Company"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.applied_job.refresh_from_db()

        self.assertEqual(
            self.applied_job.company_name,
            "Infosys"
        )

        self.assertEqual(
            self.applied_job.status,
            "offer"
        )

    def test_update_status_cannot_modify_owner(self):

        response = self.client.patch(
            self.status_url,
            {
                "status": "offer",
                "user": self.other_user.pk
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.applied_job.refresh_from_db()

        self.assertEqual(
            self.applied_job.user_id,
            self.user.pk
        )

    def test_update_status_rejects_cross_user_access(self):

        response = self.client.patch(
            self.other_status_url,
            {"status": "rejected"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

        self.other_job.refresh_from_db()

        self.assertEqual(
            self.other_job.status,
            "offer"
        )

    def test_update_status_rejects_put(self):

        response = self.client.put(
            self.status_url,
            {"status": "offer"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED
        )

    # ----------------------------------
    # AUTHENTICATION TESTS
    # ----------------------------------

    def test_summary_requires_authentication(self):

        self.client.credentials()

        response = self.client.get(
            self.summary_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_active_requires_authentication(self):

        self.client.credentials()

        response = self.client.get(
            self.active_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_status_update_requires_authentication(self):

        self.client.credentials()

        response = self.client.patch(
            self.status_url,
            {"status": "offer"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    # ----------------------------------
    # QUERY OPTIMIZATION TEST
    # ----------------------------------

    def test_summary_uses_single_job_query(self):

        with CaptureQueriesContext(
            connection
        ) as queries:

            response = self.client.get(
                self.summary_url
            )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        table_name = (
            JobApplication._meta.db_table.lower()
        )

        job_queries = [
            query
            for query in queries.captured_queries
            if table_name in query["sql"].lower()
        ]

        self.assertEqual(
            len(job_queries),
            1
        )


# ----------------------------------
# REUSABLE PERMISSION TESTS
# ----------------------------------

class IsOwnerPermissionTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.user = User.objects.create_user(
            email="permission@example.com",
            password="PermissionSecure@4821"
        )

        cls.other_user = User.objects.create_user(
            email="other_permission@example.com",
            password="OtherSecure@4821"
        )

        cls.job = JobApplication.objects.create(
            user=cls.user,
            company_name="Test Company",
            job_title="Python Developer"
        )

    def test_owner_permission_allows_owner(self):

        permission = IsOwner()

        request = SimpleNamespace(
            user=self.user
        )

        self.assertTrue(
            permission.has_object_permission(
                request,
                None,
                self.job
            )
        )

    def test_owner_permission_rejects_non_owner(self):

        permission = IsOwner()

        for user in [
            self.other_user,
            AnonymousUser()
        ]:

            with self.subTest(user=user):

                request = SimpleNamespace(
                    user=user
                )

                self.assertFalse(
                    permission.has_object_permission(
                        request,
                        None,
                        self.job
                    )
                )
