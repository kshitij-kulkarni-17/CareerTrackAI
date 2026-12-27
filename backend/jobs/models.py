from django.db import models


from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db.models import Q, F
from django.utils import timezone


class JobApplication(models.Model):

    class Status(models.TextChoices):

        SAVED = "saved", "Saved"
        APPLIED = "applied", "Applied"
        SHORTLISTED = "shortlisted", "Shortlisted"
        INTERVIEW = "interview", "Interview"
        OFFER = "offer", "Offer"
        ACCEPTED = "accepted", "Accepted"
        REJECTED = "rejected", "Rejected"
        WITHDRAWN = "withdrawn", "Withdrawn"

    class WorkMode(models.TextChoices):

        ONSITE = "onsite", "On-site"
        REMOTE = "remote", "Remote"
        HYBRID = "hybrid", "Hybrid"
        UNKNOWN = "unknown", "Not specified"

    class EmploymentType(models.TextChoices):

        FULL_TIME = "full_time", "Full-time"
        PART_TIME = "part_time", "Part-time"
        INTERNSHIP = "internship", "Internship"
        CONTRACT = "contract", "Contract"
        FREELANCE = "freelance", "Freelance"
        UNKNOWN = "unknown", "Not specified"

    class Priority(models.TextChoices):

        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"

    class Source(models.TextChoices):

        LINKEDIN = "linkedin", "LinkedIn"
        NAUKRI = "naukri", "Naukri"
        INDEED = "indeed", "Indeed"
        COMPANY_WEBSITE = "company_website", "Company Website"
        REFERRAL = "referral", "Referral"
        CAMPUS_DRIVE = "campus_drive", "Campus Drive"
        OTHER = "other", "Other"

    class Currency(models.TextChoices):

        INR = "INR", "Indian Rupee"
        USD = "USD", "US Dollar"
        EUR = "EUR", "Euro"
        GBP = "GBP", "British Pound"


    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="job_applications",
    )

    company_name = models.CharField(
        max_length=150
    )

    job_title = models.CharField(
        max_length=150
    )

    job_description = models.TextField(
        blank=True
    )

    job_url = models.URLField(
        max_length=500,
        blank=True
    )

    location = models.CharField(
        max_length=150,
        blank=True
    )

    work_mode = models.CharField(
        max_length=10,
        choices=WorkMode.choices,
        default=WorkMode.UNKNOWN
    )

    employment_type = models.CharField(
        max_length=20,
        choices=EmploymentType.choices,
        default=EmploymentType.UNKNOWN
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.SAVED
    )

    priority = models.CharField(
        max_length=10,
        choices=Priority.choices,
        default=Priority.MEDIUM
    )

    source = models.CharField(
        max_length=20,
        choices=Source.choices,
        default=Source.OTHER
    )

    salary_min = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[
            MinValueValidator(Decimal("0.00"))
        ]
    )

    salary_max = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[
            MinValueValidator(Decimal("0.00"))
        ]
    )

    currency = models.CharField(
        max_length=3,
        choices=Currency.choices,
        default=Currency.INR
    )

    applied_date = models.DateField(
        null=True,
        blank=True
    )

    application_deadline = models.DateField(
        null=True,
        blank=True
    )

    interview_date = models.DateField(
        null=True,
        blank=True,
        help_text="Scheduled interview date"
    )

    follow_up_date = models.DateField(
        null=True,
        blank=True,
        help_text="Scheduled follow-up date"
    )

    notes = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:

        ordering = ["-created_at", "-id"]

        verbose_name = "Job Application"

        verbose_name_plural = "Job Applications"

        indexes = [
            models.Index(
                fields=["user", "status"],
                name="job_user_status_idx"
            ),
            models.Index(
                fields=["user", "-created_at"],
                name="job_user_created_idx"
            ),
            models.Index(
                fields=["user", "priority"],
                name="job_user_priority_idx"
            ),
        ]

        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(salary_min__isnull=True)
                    | Q(salary_min__gte=0)
                ),
                name="job_salary_min_nonnegative"
            ),
            models.CheckConstraint(
                condition=(
                    Q(salary_max__isnull=True)
                    | Q(salary_max__gte=0)
                ),
                name="job_salary_max_nonnegative"
            ),
            models.CheckConstraint(
                condition=(
                    Q(salary_min__isnull=True)
                    | Q(salary_max__isnull=True)
                    | Q(salary_max__gte=F("salary_min"))
                ),
                name="job_valid_salary_range"
            ),
        ]

    def clean(self):

        super().clean()

        errors = {}

        if (
            self.salary_min is not None
            and self.salary_max is not None
            and self.salary_min > self.salary_max
        ):
            errors["salary_max"] = (
                "Maximum salary must be greater than "
                "or equal to minimum salary."
            )

        if (
            self.applied_date
            and self.applied_date > timezone.localdate()
        ):
            errors["applied_date"] = (
                "Application date cannot be in the future."
            )

        if errors:
            raise ValidationError(errors)

    def __str__(self):

        return f"{self.job_title} at {self.company_name}"

class JobStatusHistory(models.Model):
    job_application = models.ForeignKey(
        JobApplication,
        on_delete=models.CASCADE,
        related_name="status_history"
    )

    previous_status = models.CharField(
        max_length=JobApplication._meta.get_field("status").max_length,
        choices=JobApplication._meta.get_field("status").choices,
        null = True,
        blank = True
    )

    new_status = models.CharField( 
        max_length = JobApplication._meta.get_field("status").max_length,choices=JobApplication._meta.get_field("status").choices

    )

    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="job_status_changes"
    )

    changed_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:

        ordering = ["-changed_at","-pk"]
        verbose_name = "Job Status History"
        verbose_name_plural = "Job Status Histories"

        indexes = [
            models.Index(
                fields=["job_application","changed_at","-id"],
                name="job_hist_app_time_idx"
            )
        ]

        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(previous_status__isnull=True)
                    | ~Q(previous_status=F("new_status"))
                ),
                name="job_hist_status_changed"
            )
        ]

    def __str__(self):

        previous = self.previous_status or "Initial"

        return(
            f"{self.job_application.company_name}: "
            f"{previous} -> {self.new_status}"
        )