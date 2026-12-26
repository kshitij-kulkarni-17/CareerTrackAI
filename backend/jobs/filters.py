
from django_filters import rest_framework as filters

from .models import JobApplication


from rest_framework.filters import OrderingFilter

class JobApplicationFilter(filters.FilterSet):

    # Text filters

    company = filters.CharFilter(
        field_name="company_name",
        lookup_expr="icontains"
    )

    job_title = filters.CharFilter(
        field_name="job_title",
        lookup_expr="icontains"
    )

    location = filters.CharFilter(
        field_name="location",
        lookup_expr="icontains"
    )

    # Salary filters

    min_salary = filters.NumberFilter(
        field_name="salary_min",
        lookup_expr="gte",
        min_value=0
    )

    max_salary = filters.NumberFilter(
        field_name="salary_max",
        lookup_expr="lte",
        min_value=0
    )

    # Application date filters

    applied_from = filters.DateFilter(
        field_name="applied_date",
        lookup_expr="gte"
    )

    applied_to = filters.DateFilter(
        field_name="applied_date",
        lookup_expr="lte"
    )

    # Interview date filters

    interview_from = filters.DateFilter(
        field_name="interview_date",
        lookup_expr="gte"
    )

    interview_to = filters.DateFilter(
        field_name="interview_date",
        lookup_expr="lte"
    )

    # Custom boolean filters

    has_interview = filters.BooleanFilter(
        method="filter_has_interview"
    )

    has_follow_up = filters.BooleanFilter(
        method="filter_has_follow_up"
    )

    is_active = filters.BooleanFilter(
        method="filter_is_active"
    )

    class Meta:

        model = JobApplication

        fields = [
            "status",
            "priority",
            "work_mode",
            "employment_type",
            "source",
        ]

    def filter_has_interview(
        self, queryset, name, value
    ):
        if value is None:
            return queryset

        return queryset.filter(
            interview_date__isnull=not value
        )

    def filter_has_follow_up(
        self, queryset, name, value
    ):

        return queryset.filter(
            follow_up_date__isnull=not value
        )

    def filter_is_active(
        self, queryset, name, value
    ):

        active_statuses = [
            "applied",
            "shortlisted",
            "interview",
            "offer",
        ]

        if value:

            return queryset.filter(
                status__in=active_statuses
            )

        return queryset.exclude(
            status__in=active_statuses
        )



class StableOrderingFilter(OrderingFilter):

    def get_ordering(
        self, request, queryset, view
    ):

        ordering = super().get_ordering(
            request,
            queryset,
            view
        )

        ordering = list(ordering or [])

        ordering_fields = {
            field.lstrip("-")
            for field in ordering
        }

        if not ordering_fields.intersection(
            {"id", "pk"}
        ):

            ordering.append("-pk")

        return ordering
