from django.test import TestCase

from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone

from .models import JobApplication


User = get_user_model()


class JobApplicationModelTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.user = User.objects.create_user(
            email="jobs@example.com",
            password="JobsSecure@4821"
        )

        cls.other_user = User.objects.create_user(
            email="otherjobs@example.com",
            password="OtherSecure@4821"
        )

    def build_job(self, **kwargs):

        data = {
            "user": self.user,
            "company_name": "Infosys",
            "job_title": "Python Developer",
        }

        data.update(kwargs)

        return JobApplication(**data)

    def create_job(self, **kwargs):

        job = self.build_job(**kwargs)

        job.full_clean()

        job.save()

        return job

    def test_create_job_application(self):

        job = self.create_job()

        self.assertIsNotNone(job.pk)

        self.assertEqual(
            job.company_name,
            "Infosys"
        )

        self.assertEqual(
            job.job_title,
            "Python Developer"
        )

        self.assertEqual(
            job.user,
            self.user
        )

    def test_default_status(self):

        job = self.create_job()

        self.assertEqual(
            job.status,
            JobApplication.Status.SAVED
        )

    def test_default_priority(self):

        job = self.create_job()

        self.assertEqual(
            job.priority,
            JobApplication.Priority.MEDIUM
        )

    def test_default_work_mode(self):

        job = self.create_job()

        self.assertEqual(
            job.work_mode,
            JobApplication.WorkMode.UNKNOWN
        )

    def test_string_representation(self):

        job = self.create_job()

        self.assertEqual(
            str(job),
            "Python Developer at Infosys"
        )

    def test_user_reverse_relationship(self):

        job = self.create_job()

        self.assertIn(
            job,
            self.user.job_applications.all()
        )

    def test_user_can_have_multiple_applications(self):

        self.create_job()

        self.create_job(
            company_name="TCS",
            job_title="Software Engineer"
        )

        self.assertEqual(
            self.user.job_applications.count(),
            2
        )

    def test_applications_belong_to_correct_user(self):

        own_job = self.create_job()

        other_job = self.create_job(
            user=self.other_user,
            company_name="Accenture"
        )

        applications = self.user.job_applications.all()

        self.assertIn(own_job, applications)

        self.assertNotIn(other_job, applications)

    def test_job_deleted_when_user_deleted(self):

        job = self.create_job()

        job_id = job.pk

        self.user.delete()

        self.assertFalse(
            JobApplication.objects.filter(
                pk=job_id
            ).exists()
        )

    def test_invalid_status_rejected(self):

        job = self.build_job(
            status="invalid_status"
        )

        with self.assertRaises(ValidationError) as error:

            job.full_clean()

        self.assertIn(
            "status",
            error.exception.message_dict
        )

    def test_invalid_work_mode_rejected(self):

        job = self.build_job(
            work_mode="invalid_mode"
        )

        with self.assertRaises(ValidationError):

            job.full_clean()

    def test_company_name_is_required(self):

        job = self.build_job(
            company_name=""
        )

        with self.assertRaises(ValidationError) as error:

            job.full_clean()

        self.assertIn(
            "company_name",
            error.exception.message_dict
        )

    def test_job_title_is_required(self):

        job = self.build_job(
            job_title=""
        )

        with self.assertRaises(ValidationError):

            job.full_clean()

    def test_valid_salary_range(self):

        job = self.create_job(
            salary_min=Decimal("400000.00"),
            salary_max=Decimal("600000.00")
        )

        self.assertEqual(
            job.salary_min,
            Decimal("400000.00")
        )

        self.assertEqual(
            job.salary_max,
            Decimal("600000.00")
        )

    def test_invalid_salary_range_validation(self):

        job = self.build_job(
            salary_min=Decimal("800000.00"),
            salary_max=Decimal("500000.00")
        )

        with self.assertRaises(ValidationError) as error:

            job.full_clean()

        self.assertIn(
            "salary_max",
            error.exception.message_dict
        )

    def test_invalid_salary_range_database_constraint(self):

        with self.assertRaises(IntegrityError):

            with transaction.atomic():

                JobApplication.objects.create(
                    user=self.user,
                    company_name="Test Company",
                    job_title="Backend Developer",
                    salary_min=Decimal("800000.00"),
                    salary_max=Decimal("500000.00")
                )

    def test_negative_salary_database_constraint(self):

        with self.assertRaises(IntegrityError):

            with transaction.atomic():

                JobApplication.objects.create(
                    user=self.user,
                    company_name="Test Company",
                    job_title="Backend Developer",
                    salary_min=Decimal("-1000.00")
                )

    def test_optional_salary_fields(self):

        job = self.create_job()

        self.assertIsNone(job.salary_min)

        self.assertIsNone(job.salary_max)

    def test_future_application_date_rejected(self):

        job = self.build_job(
            applied_date=(
                timezone.localdate()
                + timedelta(days=5)
            )
        )

        with self.assertRaises(ValidationError) as error:

            job.full_clean()

        self.assertIn(
            "applied_date",
            error.exception.message_dict
        )

    def test_default_ordering(self):

        first_job = self.create_job(
            company_name="First Company"
        )

        second_job = self.create_job(
            company_name="Second Company"
        )

        applications = list(
            self.user.job_applications.all()
        )

        self.assertEqual(
            applications,
            [second_job, first_job]
        )

