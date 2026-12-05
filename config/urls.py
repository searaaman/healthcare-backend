from django.urls import include, path

urlpatterns = [
    path("api/auth/", include("accounts.urls")),
    path("api/", include("patients.urls")),
    path("api/", include("doctors.urls")),
]
