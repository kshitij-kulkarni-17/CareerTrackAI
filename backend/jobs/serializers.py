
from django.utils import timezone
from rest_framework import serializers

from .models import (
    JobApplication,JobStatusHistory,
)


class JobApplicationSerializer(serializers.ModelSerializer):

    status_display = serializers.CharField(
        source="get_status_display",
        read_only=True
    )

    priority_display = serializers.CharField(
        source="get_priority_display",
        read_only=True
    )

    work_mode_display = serializers.CharField(
        source="get_work_mode_display",
        read_only=True
    )

    employment_type_display = serializers.CharField(
        source="get_employment_type_display",
        read_only=True
    )

    class Meta:

        model = JobApplication

        fields = (
            "id",
            "user",
            "company_name",
            "job_title",
            "job_description",
            "job_url",
            "location",
            "work_mode",
            "work_mode_display",
            "employment_type",
            "employment_type_display",
            "status",
            "status_display",
            "priority",
            "priority_display",
            "source",
            "salary_min",
            "salary_max",
            "currency",
            "applied_date",
            "application_deadline",
            "interview_date",
            "follow_up_date",
            "notes",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "id",
            "user",
            "created_at",
            "updated_at",
        )

    def validate_company_name(self, value):

        value = value.strip()

        if not value:

            raise serializers.ValidationError(
                "Company name cannot be empty."
            )

        return value

    def validate_job_title(self, value):

        value = value.strip()

        if not value:

            raise serializers.ValidationError(
                "Job title cannot be empty."
            )

        return value

    def validate_applied_date(self, value):

        if value and value > timezone.localdate():

            raise serializers.ValidationError(
                "Application date cannot be in the future."
            )

        return value

    def validate(self, attrs):

        instance = self.instance

        salary_min = attrs.get(
            "salary_min",
            getattr(instance, "salary_min", None)
        )

        salary_max = attrs.get(
            "salary_max",
            getattr(instance, "salary_max", None)
        )

        if (
            salary_min is not None
            and salary_max is not None
            and salary_min > salary_max
        ):

            raise serializers.ValidationError({
                "salary_max": (
                    "Maximum salary must be greater than "
                    "or equal to minimum salary."
                )
            })

        return attrs



class JobStatusUpdateSerializer(
    serializers.ModelSerializer
):

    class Meta:

        model = JobApplication

        fields = ("status",)

        extra_kwargs = {
            "status": {
                "required": True
            }
        }


class JobStatusHistorySerializer(serializers.ModelSerializer):

    previous_status_display = serializers.CharField(
        source="get_previous_status_display",
        read_only=True,
        allow_null=True
    )

    new_status_display = serializers.CharField(
        source="get_new_status_display",
        read_only=True

    )

    changed_by = serializers.IntegerField(
        source="changed_by_id",
        read_only=True,
        allow_null=True
    )

    class Meta:

        model = JobStatusHistory

        fields = [
            "id",
            "job_application",
            "previous_status",
            "previous_status_display",
            "new_status",
            "new_status_display",
            "changed_by",   
            "changed_at",
        ]


        read_only_fields = fields