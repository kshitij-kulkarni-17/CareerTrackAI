
from rest_framework.routers import SimpleRouter

from .views import JobApplicationViewSet


app_name = "jobs"


router = SimpleRouter()


router.register(
    r"",
    JobApplicationViewSet,
    basename="job"
)


urlpatterns = router.urls
