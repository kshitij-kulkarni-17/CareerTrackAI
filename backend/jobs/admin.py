
from django.contrib import admin

from .models import JobApplication,JobStatusHistory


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
        "status",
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


@admin.register(JobStatusHistory)
class JobStatusHistoryAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "job_application",
        "previous_status",
        "new_status",
        "changed_by",
        "changed_at",
    ]

    list_filter = [
        "previous_status",
        "new_status",
        "changed_at",
    ]

    search_fields = [
        "job_application__company_name",
        "job_application__job_title",
        "changed_by__email",

    ]

    read_only_fields = [
        "job_application",
        "previous_status",
        "new_status",
        "changed_by",
        "changed_at",
    ]

    list_select_related = [
        "job_application",
        "changed_by",
    ]

    ordering = [
        "changed_at",
        "-pk"
    ]

    def has_add_permission(self,request):

        return False

    def has_change_permission(
            self,request,obj=None
    ):
        return False

    def has_delete_permission(self,request,obj=None):
        return False
    
