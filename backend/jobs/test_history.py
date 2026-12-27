
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.db import (
    IntegrityError,
    connection,
    transaction,
)
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import AccessToken

from .models import (
    JobApplication,
    JobStatusHistory,
)


User = get_user_model()


class JobStatusHistoryTests(APITestCase):

    @classmethod
    def setUpTestData(cls):

        cls.user = User.objects.create_user(
            email="history@example.com",
            password="HistorySecure@4821"
        )

        cls.other_user = User.objects.create_user(
            email="other_history@example.com",
            password="OtherSecure@4821"
        )

    def setUp(self):

        self.list_url = reverse(
            "jobs:job-list"
        )

        token = str(
            AccessToken.for_user(self.user)
        )

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )

        self.valid_data = {
            "company_name": "History Test Company",
            "job_title": "Python Developer",
            "status": "saved",
            "priority": "high",
            "work_mode": "hybrid",
        }

        response = self.client.post(
            self.list_url,
            self.valid_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.job = JobApplication.objects.get(
            pk=response.data["id"]
        )

        self.detail_url = reverse(
            "jobs:job-detail",
            kwargs={"pk": self.job.pk}
        )

        self.history_url = reverse(
            "jobs:job-history",
            kwargs={"pk": self.job.pk}
        )

        self.status_url = reverse(
            "jobs:job-update-status",
            kwargs={"pk": self.job.pk}
        )

    def update_to_applied(self):

        response = self.client.patch(
            self.detail_url,
            {
                "status": "applied",
                "applied_date": "2026-12-10"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        return response

    # ----------------------------------
    # MODEL AND RELATIONSHIP TESTS
    # ----------------------------------

    def test_initial_history_created(self):

        self.assertEqual(
            self.job.status_history.count(),
            1
        )

        history = self.job.status_history.first()

        self.assertIsNone(
            history.previous_status
        )

        self.assertEqual(
            history.new_status,
            "saved"
        )

    def test_history_records_actor(self):

        history = self.job.status_history.first()

        self.assertEqual(
            history.changed_by,
            self.user
        )

    def test_reverse_relationship(self):

        history = self.job.status_history.first()

        self.assertEqual(
            history.job_application,
            self.job
        )

        self.assertIn(
            history,
            self.user.job_status_changes.all()
        )

    def test_same_status_database_constraint(self):

        with self.assertRaises(IntegrityError):

            with transaction.atomic():

                JobStatusHistory.objects.create(
                    job_application=self.job,
                    previous_status="saved",
                    new_status="saved",
                    changed_by=self.user
                )

    def test_delete_application_cascades_history(self):

        job_id = self.job.pk

        response = self.client.delete(
            self.detail_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )

        self.assertFalse(
            JobStatusHistory.objects.filter(
                job_application_id=job_id
            ).exists()
        )

    def test_delete_actor_sets_null(self):

        history = JobStatusHistory.objects.create(
            job_application=self.job,
            previous_status="saved",
            new_status="applied",
            changed_by=self.other_user
        )

        self.other_user.delete()

        history.refresh_from_db()

        self.assertIsNone(
            history.changed_by
        )

    # ----------------------------------
    # STATUS CHANGE TESTS
    # ----------------------------------

    def test_patch_creates_status_history(self):

        self.update_to_applied()

        self.assertEqual(
            self.job.status_history.count(),
            2
        )

        history = self.job.status_history.first()

        self.assertEqual(
            history.previous_status,
            "saved"
        )

        self.assertEqual(
            history.new_status,
            "applied"
        )

    def test_put_creates_status_history(self):

        payload = {
            **self.valid_data,
            "status": "applied",
            "applied_date": "2026-12-10"
        }

        response = self.client.put(
            self.detail_url,
            payload,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            self.job.status_history.count(),
            2
        )

        self.assertEqual(
            self.job.status_history.first().new_status,
            "applied"
        )

    def test_non_status_update_creates_no_history(self):

        response = self.client.patch(
            self.detail_url,
            {"notes": "Updated notes"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            self.job.status_history.count(),
            1
        )

    def test_same_status_creates_no_history(self):

        response = self.client.patch(
            self.detail_url,
            {"status": "saved"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            self.job.status_history.count(),
            1
        )

    def test_custom_status_action_creates_history(self):

        self.update_to_applied()

        response = self.client.patch(
            self.status_url,
            {"status": "shortlisted"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            self.job.status_history.count(),
            3
        )

        latest = self.job.status_history.first()

        self.assertEqual(
            latest.previous_status,
            "applied"
        )

        self.assertEqual(
            latest.new_status,
            "shortlisted"
        )

    def test_invalid_status_creates_no_history(self):

        response = self.client.patch(
            self.detail_url,
            {"status": "invalid_status"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.job.refresh_from_db()

        self.assertEqual(
            self.job.status,
            "saved"
        )

        self.assertEqual(
            self.job.status_history.count(),
            1
        )

    def test_multiple_status_transitions(self):

        self.update_to_applied()

        response = self.client.patch(
            self.detail_url,
            {"status": "shortlisted"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        transitions = list(
            self.job.status_history.order_by(
                "changed_at",
                "pk"
            ).values_list(
                "previous_status",
                "new_status"
            )
        )

        self.assertEqual(
            transitions,
            [
                (None, "saved"),
                ("saved", "applied"),
                ("applied", "shortlisted"),
            ]
        )

    # ----------------------------------
    # HISTORY API TESTS
    # ----------------------------------

    def test_get_history_successfully(self):

        response = self.client.get(
            self.history_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["count"],
            1
        )

        self.assertEqual(
            response.data["results"][0]["new_status"],
            "saved"
        )

    def test_history_response_fields(self):

        response = self.client.get(
            self.history_url
        )

        record = response.data["results"][0]

        expected_fields = {
            "id",
            "job_application",
            "previous_status",
            "previous_status_display",
            "new_status",
            "new_status_display",
            "changed_by",
            "changed_at",
        }

        self.assertEqual(
            set(record.keys()),
            expected_fields
        )

        self.assertEqual(
            record["changed_by"],
            self.user.pk
        )

    def test_history_newest_first(self):

        self.update_to_applied()

        response = self.client.get(
            self.history_url
        )

        records = response.data["results"]

        self.assertEqual(
            records[0]["new_status"],
            "applied"
        )

        self.assertEqual(
            records[1]["new_status"],
            "saved"
        )

    def test_history_pagination(self):

        self.update_to_applied()

        response = self.client.get(
            self.history_url,
            {"page_size": 1}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["count"],
            2
        )

        self.assertEqual(
            len(response.data["results"]),
            1
        )

        self.assertIsNotNone(
            response.data["next"]
        )

    def test_legacy_application_has_empty_history(self):

        legacy_job = JobApplication.objects.create(
            user=self.user,
            company_name="Legacy Company",
            job_title="Developer",
            status="saved"
        )

        url = reverse(
            "jobs:job-history",
            kwargs={"pk": legacy_job.pk}
        )

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["count"],
            0
        )

        self.assertEqual(
            response.data["results"],
            []
        )

    # ----------------------------------
    # SECURITY TESTS
    # ----------------------------------

    def test_history_requires_authentication(self):

        self.client.credentials()

        response = self.client.get(
            self.history_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_other_user_cannot_access_history(self):

        token = str(
            AccessToken.for_user(self.other_user)
        )

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )

        response = self.client.get(
            self.history_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    def test_history_endpoint_is_read_only(self):

        for method in ["post", "put", "patch", "delete"]:

            with self.subTest(method=method):

                request_method = getattr(
                    self.client,
                    method
                )

                response = request_method(
                    self.history_url,
                    {},
                    format="json"
                )

                self.assertEqual(
                    response.status_code,
                    status.HTTP_405_METHOD_NOT_ALLOWED
                )

        self.assertEqual(
            self.job.status_history.count(),
            1
        )

    def test_client_cannot_forge_history_actor(self):

        response = self.client.patch(
            self.detail_url,
            {
                "status": "applied",
                "applied_date": "2026-12-10",
                "changed_by": self.other_user.pk,
                "previous_status": "offer"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        history = self.job.status_history.first()

        self.assertEqual(
            history.changed_by,
            self.user
        )

        self.assertEqual(
            history.previous_status,
            "saved"
        )

    # ----------------------------------
    # TRANSACTION TESTS
    # ----------------------------------

    def test_creation_rolls_back_on_history_failure(self):

        initial_count = JobApplication.objects.count()

        payload = {
            **self.valid_data,
            "company_name": "Rollback Company"
        }

        with patch(
            "jobs.services.JobStatusHistory.objects.create",
            side_effect=RuntimeError(
                "Simulated history failure"
            )
        ):

            with self.assertRaises(RuntimeError):

                self.client.post(
                    self.list_url,
                    payload,
                    format="json"
                )

        self.assertEqual(
            JobApplication.objects.count(),
            initial_count
        )

        self.assertFalse(
            JobApplication.objects.filter(
                company_name="Rollback Company"
            ).exists()
        )

    def test_update_rolls_back_on_history_failure(self):

        with patch(
            "jobs.services.JobStatusHistory.objects.create",
            side_effect=RuntimeError(
                "Simulated history failure"
            )
        ):

            with self.assertRaises(RuntimeError):

                self.client.patch(
                    self.detail_url,
                    {
                        "status": "applied",
                        "applied_date": "2026-12-10"
                    },
                    format="json"
                )

        self.job.refresh_from_db()

        self.assertEqual(
            self.job.status,
            "saved"
        )

        self.assertEqual(
            self.job.status_history.count(),
            1
        )

    # ----------------------------------
    # QUERY EFFICIENCY TEST
    # ----------------------------------

    def test_history_uses_two_history_queries(self):

        self.update_to_applied()

        with CaptureQueriesContext(
            connection
        ) as queries:

            response = self.client.get(
                self.history_url
            )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        table_name = (
            JobStatusHistory._meta.db_table.lower()
        )

        history_queries = [
            query
            for query in queries.captured_queries
            if table_name in query["sql"].lower()
        ]

        self.assertEqual(
            len(history_queries),
            2
        )
