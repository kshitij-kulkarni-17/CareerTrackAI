
from django.contrib import admin

from .models import JobApplication


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "company_name",
        "job_title",
        "user",
        "status",
        "priority",
        "work_mode",
        "applied_date",
        "created_at",
    )

    list_filter = (
        "status",
        "priority",
        "work_mode",
        "employment_type",
        "source",
        "currency",
        "created_at",
    )

    search_fields = (
        "company_name",
        "job_title",
        "user__email",
        "location",
    )

    ordering = (
        "-created_at",
        "-id",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    list_select_related = (
        "user",
    )

    list_per_page = 25

    autocomplete_fields = (
        "user",
    )

    date_hierarchy = "created_at"

    fieldsets = (
        (
            "Ownership",
            {
                "fields": (
                    "user",
                )
            }
        ),
        (
            "Job Information",
            {
                "fields": (
                    "company_name",
                    "job_title",
                    "job_description",
                    "job_url",
                    "location",
                    "work_mode",
                    "employment_type",
                )
            }
        ),
        (
            "Application Tracking",
            {
                "fields": (
                    "status",
                    "priority",
                    "source",
                    "applied_date",
                    "application_deadline",
                )
            }
        ),
        (
            "Salary Information",
            {
                "fields": (
                    "salary_min",
                    "salary_max",
                    "currency",
                )
            }
        ),
        (
            "Additional Information",
            {
                "fields": (
                    "notes",
                )
            }
        ),
        (
            "Timestamps",
            {
                "fields": (
                    "created_at",
                    "updated_at",
                )
            }
        ),
    )

