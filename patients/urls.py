from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import MappingDetailView, MappingListCreateView, PatientViewSet

router = DefaultRouter()
router.include_root_view = False
router.register("patients", PatientViewSet, basename="patient")

urlpatterns = router.urls + [
    path("mappings/", MappingListCreateView.as_view(), name="mapping-list"),
    path("mappings/<int:pk>/", MappingDetailView.as_view(), name="mapping-detail"),
]
