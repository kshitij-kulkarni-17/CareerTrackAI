
from django.db.models import Count, Q

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import JobApplication
from .permissions import IsOwner
from .serializers import (
    JobApplicationSerializer,
    JobStatusUpdateSerializer,
    JobStatusHistorySerializer,
)


from django_filters.rest_framework import (
    DjangoFilterBackend,
)

from rest_framework.filters import SearchFilter

from .filters import (
    JobApplicationFilter,
    StableOrderingFilter,
)

from .pagination import JobApplicationPagination

from .services import JobApplicationService



class JobApplicationViewSet(viewsets.ModelViewSet):

    serializer_class = JobApplicationSerializer

    permission_classes = [
        IsAuthenticated,
        IsOwner,
    ]

     # Filtering backends

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        StableOrderingFilter,
    ]

    filterset_class = JobApplicationFilter

     # Search configuration

    search_fields = [
        "company_name",
        "job_title",
        "job_description",
        "location",
    ]

     # Ordering configuration

    ordering_fields = [
        "company_name",
        "job_title",
        "salary_min",
        "salary_max",
        "applied_date",
        "interview_date",
        "follow_up_date",
        "created_at",
        "updated_at",
        "id",
    ]

    ordering = [
        "-created_at",
        "-pk",
    ]

    # Pagination configuration

    pagination_class = JobApplicationPagination

    def get_queryset(self):

        return JobApplication.objects.filter(
            user=self.request.user
        ).order_by("-created_at", "-pk")

    def filter_queryset(self, queryset):

        if self.action in ("list", "active"):

            return super().filter_queryset(
                queryset
            )

        return queryset

    def perform_create(self, serializer):

        JobApplicationService.create_application(
            serializer=serializer,
            user=self.request.user
        )


    def perform_update(self,serializer):

        JobApplicationService.update_application(
            serializer=serializer,
            user=self.request.user
        )


    def get_serializer_class(self):

        if self.action == "update_status":

            return JobStatusUpdateSerializer

        return super().get_serializer_class()

    @action(
        detail=False,
        methods=["get"],
        url_path="summary"
    )
    def summary(self, request):

        queryset = self.get_queryset()

        summary = queryset.aggregate(

            total=Count("pk"),

            saved=Count(
                "pk",
                filter=Q(status="saved")
            ),

            applied=Count(
                "pk",
                filter=Q(status="applied")
            ),

            shortlisted=Count(
                "pk",
                filter=Q(status="shortlisted")
            ),

            interview=Count(
                "pk",
                filter=Q(status="interview")
            ),

            offer=Count(
                "pk",
                filter=Q(status="offer")
            ),

            accepted=Count(
                "pk",
                filter=Q(status="accepted")
            ),

            rejected=Count(
                "pk",
                filter=Q(status="rejected")
            ),

            withdrawn=Count(
                "pk",
                filter=Q(status="withdrawn")
            ),
        )

        return Response(
            summary,
            status=status.HTTP_200_OK
        )

    @action(
        detail=False,
        methods=["get"],
        url_path="active"
    )
    def active(self, request):

        queryset = self.filter_queryset(
            self.get_queryset().filter(
                status__in=[
                    "applied",
                    "shortlisted",
                    "interview",
                    "offer",
                ]
            )
        )

        page = self.paginate_queryset(
            queryset
        )

        if page is not None:

            serializer = self.get_serializer(
                page,
                many=True
            )

            return self.get_paginated_response(
                serializer.data
            )

        serializer = self.get_serializer(
            queryset,
            many=True
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    @action(
        detail=True,
        methods=["patch"],
        url_path="update-status"
    )
    def update_status(self, request, pk=None):

        job = self.get_object()

        serializer = self.get_serializer(
            job,
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        self.perform_update(serializer)

        job.refresh_from_db()


        response_serializer = (
            JobApplicationSerializer(
                job,
                context=self.get_serializer_context()
            )
        )

        return Response(
            response_serializer.data,
            status=status.HTTP_200_OK
        )

   
    @action(
        detail=True,
        methods=["get"],
        url_path="history"
    )
    def history(self, request, pk=None):

        job = self.get_object()

        queryset = job.status_history.all()

        page = self.paginate_queryset(queryset)

        if page is not None:

            serializer = JobStatusHistorySerializer(
                page,
                many=True
            )

            return self.get_paginated_response(
                serializer.data
            )

        serializer = JobStatusHistorySerializer(
            queryset,
            many=True
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )
