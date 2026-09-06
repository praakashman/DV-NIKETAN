from django.urls import path

from . import views

app_name = "admissions"

urlpatterns = [
    path("", views.admission_info, name="info"),
    path("apply/", views.admission_apply, name="apply"),
    path("apply/success/<str:reference>/", views.admission_apply_success, name="apply_success"),
]
