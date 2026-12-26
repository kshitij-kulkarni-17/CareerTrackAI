
from datetime import date

from django.contrib.auth import get_user_model
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import AccessToken

from .models import JobApplication
from decimal import Decimal

User = get_user_model()


class JobApplicationFilterTests(APITestCase):

    @classmethod
    def setUpTestData(cls):

        cls.user = User.objects.create_user(
            email="filters@example.com",
            password="FilterSecure@4821"
        )

        cls.other_user = User.objects.create_user(
            email="other_filters@example.com",
            password="OtherSecure@4821"
        )

        cls.infosys = JobApplication.objects.create(
            user=cls.user,
            company_name="Infosys",
            job_title="Python Developer",
            job_description="Django REST APIs",
            location="Bengaluru",
            work_mode="hybrid",
            status="applied",
            priority="high",
            salary_min=500000,
            salary_max=800000,
            applied_date=date(2026, 12, 10)
        )

        cls.tcs = JobApplication.objects.create(
            user=cls.user,
            company_name="TCS",
            job_title="Backend Developer",
            job_description="Java microservices",
            location="Hyderabad",
            status="interview",
            priority="high",
            salary_min=600000,
            salary_max=900000,
            applied_date=date(2026, 12, 15),
            interview_date=date(2026, 12, 28)
        )

        cls.accenture = JobApplication.objects.create(
            user=cls.user,
            company_name="Accenture",
            job_title="Django Developer",
            job_description="Python web applications",
            location="Bengaluru",
            status="saved",
            priority="medium",
            salary_min=400000,
            salary_max=600000
        )

        cls.wipro = JobApplication.objects.create(
            user=cls.user,
            company_name="Wipro",
            job_title="Software Engineer",
            location="Pune",
            status="rejected",
            priority="low",
            salary_min=300000,
            salary_max=500000,
            applied_date=date(2026, 11, 20)
        )

        cls.ibm = JobApplication.objects.create(
            user=cls.user,
            company_name="IBM",
            job_title="Python Engineer",
            location="Bengaluru",
            status="offer",
            priority="high",
            salary_min=800000,
            salary_max=1200000,
            applied_date=date(2026, 12, 5),
            follow_up_date=date(2026, 12, 29)
        )

        cls.other_job = JobApplication.objects.create(
            user=cls.other_user,
            company_name="Other Private Company",
            job_title="Python Developer",
            status="applied",
            priority="high"
        )

    def setUp(self):

        self.list_url = reverse(
            "jobs:job-list"
        )

        self.active_url = reverse(
            "jobs:job-active"
        )

        self.summary_url = reverse(
            "jobs:job-summary"
        )

        token = str(
            AccessToken.for_user(self.user)
        )

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )

    def get_jobs(self, params=None, url=None):

        response = self.client.get(
            url or self.list_url,
            params or {}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        return response.data

    def get_ids(self, data):

        return {
            job["id"]
            for job in data["results"]
        }

    # ----------------------------------
    # STRUCTURED FILTER TESTS
    # ----------------------------------

    def test_filter_by_status(self):

        data = self.get_jobs({
            "status": "applied"
        })

        self.assertEqual(
            self.get_ids(data),
            {self.infosys.pk}
        )

    def test_filter_by_priority(self):

        data = self.get_jobs({
            "priority": "high"
        })

        self.assertEqual(
            self.get_ids(data),
            {
                self.infosys.pk,
                self.tcs.pk,
                self.ibm.pk
            }
        )

    def test_filter_by_work_mode(self):

        data = self.get_jobs({
            "work_mode": "hybrid"
        })

        expected = set(
            JobApplication.objects.filter(
                user=self.user,
                work_mode="hybrid"
            ).values_list("pk", flat=True)
        )

        self.assertIn(
            self.infosys.pk,
            expected
        )

        self.assertEqual(
            self.get_ids(data),
            expected
        )

    def test_filter_by_company_case_insensitive(self):

        data = self.get_jobs({
            "company": "INFO"
        })

        self.assertEqual(
            self.get_ids(data),
            {self.infosys.pk}
        )

    def test_filter_by_location(self):

        data = self.get_jobs({
            "location": "bengaluru"
        })

        self.assertEqual(
            self.get_ids(data),
            {
                self.infosys.pk,
                self.accenture.pk,
                self.ibm.pk
            }
        )

    def test_combined_filters(self):

        data = self.get_jobs({
            "status": "applied",
            "priority": "high",
            "location": "Bengaluru"
        })

        self.assertEqual(
            self.get_ids(data),
            {self.infosys.pk}
        )

    def test_filter_salary_range(self):

        data = self.get_jobs({
            "min_salary": 500000,
            "max_salary": 1000000
        })

        self.assertEqual(
            self.get_ids(data),
            {
                self.infosys.pk,
                self.tcs.pk
            }
        )

    def test_filter_application_date_range(self):

        data = self.get_jobs({
            "applied_from": "2026-12-01",
            "applied_to": "2026-12-31"
        })

        self.assertEqual(
            self.get_ids(data),
            {
                self.infosys.pk,
                self.tcs.pk,
                self.ibm.pk
            }
        )

    # ----------------------------------
    # CUSTOM FILTER TESTS
    # ----------------------------------

    def test_filter_has_interview_true(self):

        data = self.get_jobs({
            "has_interview": "true"
        })

        self.assertEqual(
            self.get_ids(data),
            {self.tcs.pk}
        )

    def test_filter_has_interview_false(self):

        data = self.get_jobs({
            "has_interview": "false"
        })

        self.assertEqual(
            self.get_ids(data),
            {
                self.infosys.pk,
                self.accenture.pk,
                self.wipro.pk,
                self.ibm.pk
            }
        )

    def test_filter_has_follow_up(self):

        data = self.get_jobs({
            "has_follow_up": "true"
        })

        self.assertEqual(
            self.get_ids(data),
            {self.ibm.pk}
        )

    def test_filter_active_and_inactive(self):

        scenarios = [
            (
                "true",
                {
                    self.infosys.pk,
                    self.tcs.pk,
                    self.ibm.pk
                }
            ),
            (
                "false",
                {
                    self.accenture.pk,
                    self.wipro.pk
                }
            )
        ]

        for value, expected in scenarios:

            with self.subTest(value=value):

                data = self.get_jobs({
                    "is_active": value
                })

                self.assertEqual(
                    self.get_ids(data),
                    expected
                )

    # ----------------------------------
    # SEARCH TESTS
    # ----------------------------------

    def test_search_job_title(self):

        data = self.get_jobs({
            "search": "Backend Developer"
        })

        self.assertEqual(
            self.get_ids(data),
            {self.tcs.pk}
        )

    def test_search_across_multiple_fields(self):

        data = self.get_jobs({
            "search": "PYTHON"
        })

        self.assertEqual(
            self.get_ids(data),
            {
                self.infosys.pk,
                self.accenture.pk,
                self.ibm.pk
            }
        )

    def test_search_combined_with_filter(self):

        data = self.get_jobs({
            "search": "python",
            "status": "applied"
        })

        self.assertEqual(
            self.get_ids(data),
            {self.infosys.pk}
        )

    def test_search_no_matching_results(self):

        data = self.get_jobs({
            "search": "nonexistentxyz"
        })

        self.assertEqual(data["count"], 0)

        self.assertEqual(data["results"], [])

    # ----------------------------------
    # ORDERING TESTS
    # ----------------------------------

    def test_ordering_company_ascending(self):

        data = self.get_jobs({
            "ordering": "company_name"
        })

        companies = [
            job["company_name"]
            for job in data["results"]
        ]

        self.assertEqual(
            companies,
            sorted(companies)
        )

    def test_ordering_salary_descending(self):

        data = self.get_jobs({
            "ordering": "-salary_min"
        })

        salaries = [
            Decimal(job["salary_min"])
            for job in data["results"]
        ]

        self.assertEqual(
            salaries,
            sorted(salaries, reverse=True)
        )

    def test_ordering_uses_stable_tie_breaker(self):

        self.tcs.salary_min = 500000

        self.tcs.save(
            update_fields=["salary_min"]
        )

        data = self.get_jobs({
            "ordering": "-salary_min"
        })

        tied_ids = [
            job["id"]
            for job in data["results"]
            if Decimal(job["salary_min"]) == 500000
        ]

        self.assertEqual(
            tied_ids,
            sorted(
                [self.infosys.pk, self.tcs.pk],
                reverse=True
            )
        )

    def test_invalid_ordering_uses_default(self):

        default_data = self.get_jobs()

        invalid_data = self.get_jobs({
            "ordering": "password"
        })

        self.assertEqual(
            invalid_data["results"],
            default_data["results"]
        )

    # ----------------------------------
    # PAGINATION TESTS
    # ----------------------------------

    def test_default_pagination(self):

        data = self.get_jobs()

        self.assertEqual(data["count"], 5)

        self.assertIsNone(data["next"])

        self.assertIsNone(data["previous"])

        self.assertEqual(
            len(data["results"]),
            5
        )

    def test_custom_page_size(self):

        data = self.get_jobs({
            "page_size": 2
        })

        self.assertEqual(data["count"], 5)

        self.assertEqual(
            len(data["results"]),
            2
        )

        self.assertIsNotNone(data["next"])

    def test_second_page_has_different_records(self):

        first = self.get_jobs({
            "page": 1,
            "page_size": 2
        })

        second = self.get_jobs({
            "page": 2,
            "page_size": 2
        })

        self.assertTrue(
            self.get_ids(first).isdisjoint(
                self.get_ids(second)
            )
        )

        self.assertEqual(
            len(second["results"]),
            2
        )

        self.assertIsNotNone(second["previous"])

    def test_maximum_page_size(self):

        JobApplication.objects.bulk_create([
            JobApplication(
                user=self.user,
                company_name=f"Pagination Company {i}",
                job_title="Developer"
            )
            for i in range(105)
        ])

        data = self.get_jobs({
            "page_size": 1000
        })

        self.assertEqual(data["count"], 110)

        self.assertEqual(
            len(data["results"]),
            100
        )

        self.assertIsNotNone(data["next"])

    def test_invalid_page_returns_404(self):

        response = self.client.get(
            self.list_url,
            {"page": 999999}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    # ----------------------------------
    # VALIDATION TESTS
    # ----------------------------------

    def test_invalid_filter_values(self):

        scenarios = [
            {"status": "invalid_status"},
            {"min_salary": "abc"},
            {"min_salary": -500},
            {"applied_from": "invalid-date"},
        ]

        for params in scenarios:

            with self.subTest(params=params):

                response = self.client.get(
                    self.list_url,
                    params
                )

                self.assertEqual(
                    response.status_code,
                    status.HTTP_400_BAD_REQUEST
                )

                field = next(iter(params))

                self.assertIn(
                    field,
                    response.data
                )

    # ----------------------------------
    # SECURITY TESTS
    # ----------------------------------

    def test_filters_cannot_expose_other_users_jobs(self):

        data = self.get_jobs({
            "search": "python",
            "status": "applied",
            "user": self.other_user.pk
        })

        self.assertEqual(
            self.get_ids(data),
            {self.infosys.pk}
        )

        self.assertNotIn(
            self.other_job.pk,
            self.get_ids(data)
        )

    def test_filtering_requires_authentication(self):

        self.client.credentials()

        response = self.client.get(
            self.list_url,
            {"status": "applied"}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    # ----------------------------------
    # CUSTOM ACTION REGRESSION TESTS
    # ----------------------------------

    def test_active_action_supports_filters_and_pagination(self):

        data = self.get_jobs(
            {
                "priority": "high",
                "page_size": 2
            },
            url=self.active_url
        )

        self.assertEqual(data["count"], 3)

        self.assertEqual(
            len(data["results"]),
            2
        )

        self.assertIsNotNone(data["next"])

        for job in data["results"]:

            self.assertEqual(
                job["priority"],
                "high"
            )

            self.assertIn(
                job["status"],
                [
                    "applied",
                    "shortlisted",
                    "interview",
                    "offer"
                ]
            )

    def test_detail_and_summary_ignore_collection_filters(self):

        detail_url = reverse(
            "jobs:job-detail",
            kwargs={"pk": self.infosys.pk}
        )

        detail = self.client.get(
            detail_url,
            {"status": "rejected"}
        )

        self.assertEqual(
            detail.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            detail.data["id"],
            self.infosys.pk
        )

        summary = self.client.get(
            self.summary_url,
            {"status": "rejected"}
        )

        self.assertEqual(
            summary.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            summary.data["total"],
            5
        )


    def test_paginated_list_uses_two_job_queries(self):

        with CaptureQueriesContext(
            connection
        ) as queries:

            response = self.client.get(
                self.list_url,
                {
                    "status": "applied",
                    "page_size": 2
                }
            )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["count"],
            1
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
            2
        )
