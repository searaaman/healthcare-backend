from rest_framework.routers import DefaultRouter

from .views import DoctorViewSet

router = DefaultRouter()
router.include_root_view = False
router.register("doctors", DoctorViewSet, basename="doctor")

urlpatterns = router.urls
