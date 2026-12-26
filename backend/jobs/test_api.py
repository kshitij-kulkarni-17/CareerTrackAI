
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from .models import JobApplication


User = get_user_model()


class JobApplicationAPITests(APITestCase):

    @classmethod
    def setUpTestData(cls):

        cls.user = User.objects.create_user(
            email="apiuser@example.com",
            password="ApiSecure@4821"
        )

        cls.other_user = User.objects.create_user(
            email="otherapi@example.com",
            password="OtherSecure@4821"
        )

        cls.job = JobApplication.objects.create(
            user=cls.user,
            company_name="Infosys",
            job_title="Python Developer",
            salary_min=Decimal("400000.00"),
            salary_max=Decimal("600000.00")
        )

        cls.other_job = JobApplication.objects.create(
            user=cls.other_user,
            company_name="Accenture",
            job_title="Software Engineer"
        )

    def setUp(self):

        self.list_url = reverse(
            "jobs:job-list"
        )

        self.detail_url = reverse(
            "jobs:job-detail",
            kwargs={"pk": self.job.pk}
        )

        self.other_detail_url = reverse(
            "jobs:job-detail",
            kwargs={"pk": self.other_job.pk}
        )

        access_token = str(
            RefreshToken.for_user(
                self.user
            ).access_token
        )

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {access_token}"
        )

    def valid_payload(self, **kwargs):

        data = {
            "company_name": "TCS",
            "job_title": "Backend Developer",
            "location": "Bengaluru",
            "status": "applied",
            "salary_min": "400000.00",
            "salary_max": "600000.00",
        }

        data.update(kwargs)

        return data

    def get_results(self, response):

        if isinstance(response.data, dict):

            return response.data["results"]

        return response.data

    # ----------------------------------
    # CREATE API TESTS
    # ----------------------------------

    def test_create_job_application(self):

        response = self.client.post(
            self.list_url,
            self.valid_payload(),
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertTrue(
            JobApplication.objects.filter(
                pk=response.data["id"],
                user=self.user
            ).exists()
        )

    def test_create_assigns_authenticated_owner(self):

        response = self.client.post(
            self.list_url,
            self.valid_payload(),
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        job = JobApplication.objects.get(
            pk=response.data["id"]
        )

        self.assertEqual(job.user, self.user)

    def test_create_ignores_supplied_owner(self):

        response = self.client.post(
            self.list_url,
            self.valid_payload(
                user=self.other_user.pk
            ),
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        job = JobApplication.objects.get(
            pk=response.data["id"]
        )

        self.assertEqual(job.user, self.user)

    def test_create_with_minimum_required_fields(self):

        response = self.client.post(
            self.list_url,
            {
                "company_name": "Wipro",
                "job_title": "Software Engineer"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertEqual(
            response.data["status"],
            "saved"
        )

        self.assertIsNone(
            response.data["salary_min"]
        )

    def test_create_missing_company_name(self):

        data = self.valid_payload()

        data.pop("company_name")

        response = self.client.post(
            self.list_url,
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn(
            "company_name",
            response.data
        )

    def test_create_blank_job_title(self):

        response = self.client.post(
            self.list_url,
            self.valid_payload(job_title="   "),
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn(
            "job_title",
            response.data
        )

    def test_create_invalid_status(self):

        response = self.client.post(
            self.list_url,
            self.valid_payload(status="invalid"),
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("status", response.data)

    def test_create_invalid_work_mode(self):

        response = self.client.post(
            self.list_url,
            self.valid_payload(work_mode="invalid"),
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("work_mode", response.data)

    def test_create_negative_salary(self):

        response = self.client.post(
            self.list_url,
            self.valid_payload(
                salary_min="-5000.00"
            ),
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn(
            "salary_min",
            response.data
        )

    def test_create_invalid_salary_range(self):

        response = self.client.post(
            self.list_url,
            self.valid_payload(
                salary_min="800000.00",
                salary_max="500000.00"
            ),
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn(
            "salary_max",
            response.data
        )

    def test_create_future_application_date(self):

        future_date = (
            timezone.localdate()
            + timedelta(days=5)
        )

        response = self.client.post(
            self.list_url,
            self.valid_payload(
                applied_date=future_date.isoformat()
            ),
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn(
            "applied_date",
            response.data
        )

    def test_create_invalid_job_url(self):

        response = self.client.post(
            self.list_url,
            self.valid_payload(
                job_url="invalid-url"
            ),
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn(
            "job_url",
            response.data
        )

    # ----------------------------------
    # LIST AND RETRIEVE API TESTS
    # ----------------------------------

    def test_list_job_applications(self):

        response = self.client.get(
            self.list_url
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
            len(self.get_results(response)),
            1
        )

    def test_list_excludes_other_users_jobs(self):

        response = self.client.get(
            self.list_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        job_ids = [
            job["id"]
            for job in self.get_results(response)
        ]

        self.assertIn(
            self.job.pk,
            job_ids
        )

        self.assertNotIn(
            self.other_job.pk,
            job_ids
        )

    def test_retrieve_own_application(self):

        response = self.client.get(
            self.detail_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["id"],
            self.job.pk
        )

    def test_retrieve_other_users_application(self):

        response = self.client.get(
            self.other_detail_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    def test_retrieve_nonexistent_application(self):

        url = reverse(
            "jobs:job-detail",
            kwargs={"pk": 999999}
        )

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    def test_display_fields_are_returned(self):

        response = self.client.get(
            self.detail_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["status_display"],
            "Saved"
        )

        self.assertEqual(
            response.data["priority_display"],
            "Medium"
        )

        self.assertEqual(
            response.data["work_mode_display"],
            "Not specified"
        )

        self.assertEqual(
            response.data["employment_type_display"],
            "Not specified"
        )

    # ----------------------------------
    # UPDATE API TESTS
    # ----------------------------------

    def test_patch_application_status(self):

        response = self.client.patch(
            self.detail_url,
            {"status": "interview"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.job.refresh_from_db()

        self.assertEqual(
            self.job.status,
            "interview"
        )

        self.assertEqual(
            self.job.company_name,
            "Infosys"
        )

    def test_put_application(self):

        response = self.client.put(
            self.detail_url,
            self.valid_payload(
                company_name="New Company",
                job_title="Django Developer"
            ),
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.job.refresh_from_db()

        self.assertEqual(
            self.job.company_name,
            "New Company"
        )

        self.assertEqual(
            self.job.job_title,
            "Django Developer"
        )

    def test_put_requires_required_fields(self):

        response = self.client.put(
            self.detail_url,
            {"status": "interview"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn(
            "company_name",
            response.data
        )

        self.assertIn(
            "job_title",
            response.data
        )

    def test_patch_other_users_application(self):

        response = self.client.patch(
            self.other_detail_url,
            {"status": "interview"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

        self.other_job.refresh_from_db()

        self.assertEqual(
            self.other_job.status,
            "saved"
        )

    def test_put_other_users_application(self):

        response = self.client.put(
            self.other_detail_url,
            self.valid_payload(),
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

        self.other_job.refresh_from_db()

        self.assertEqual(
            self.other_job.company_name,
            "Accenture"
        )

    def test_patch_cannot_change_owner(self):

        response = self.client.patch(
            self.detail_url,
            {
                "user": self.other_user.pk,
                "priority": "high"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.job.refresh_from_db()

        self.assertEqual(
            self.job.user,
            self.user
        )

        self.assertEqual(
            self.job.priority,
            "high"
        )

    def test_patch_min_salary_above_existing_max(self):

        response = self.client.patch(
            self.detail_url,
            {"salary_min": "800000.00"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn(
            "salary_max",
            response.data
        )

        self.job.refresh_from_db()

        self.assertEqual(
            self.job.salary_min,
            Decimal("400000.00")
        )

    def test_patch_max_salary_below_existing_min(self):

        response = self.client.patch(
            self.detail_url,
            {"salary_max": "300000.00"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn(
            "salary_max",
            response.data
        )

    def test_patch_salary_to_null(self):

        response = self.client.patch(
            self.detail_url,
            {"salary_min": None},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.job.refresh_from_db()

        self.assertIsNone(
            self.job.salary_min
        )

    # ----------------------------------
    # DELETE API TESTS
    # ----------------------------------

    def test_delete_own_application(self):

        job_id = self.job.pk

        response = self.client.delete(
            self.detail_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )

        self.assertFalse(
            JobApplication.objects.filter(
                pk=job_id
            ).exists()
        )

    def test_delete_other_users_application(self):

        response = self.client.delete(
            self.other_detail_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

        self.assertTrue(
            JobApplication.objects.filter(
                pk=self.other_job.pk
            ).exists()
        )

    # ----------------------------------
    # AUTHENTICATION TESTS
    # ----------------------------------

    def test_unauthenticated_list_rejected(self):

        self.client.credentials()

        response = self.client.get(
            self.list_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_unauthenticated_create_rejected(self):

        self.client.credentials()

        response = self.client.post(
            self.list_url,
            self.valid_payload(),
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_invalid_access_token_rejected(self):

        self.client.credentials(
            HTTP_AUTHORIZATION="Bearer invalid-token"
        )

        response = self.client.get(
            self.list_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )
