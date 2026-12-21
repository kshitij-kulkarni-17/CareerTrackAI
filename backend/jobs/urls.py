
from django.urls import path

from .views import (
    JobApplicationListCreateAPIView,
    JobApplicationDetailAPIView,
)


app_name = "jobs"


urlpatterns = [

    path(
        "",
        JobApplicationListCreateAPIView.as_view(),
        name="job-list-create"
    ),

    path(
        "<int:pk>/",
        JobApplicationDetailAPIView.as_view(),
        name="job-detail"
    ),

]
