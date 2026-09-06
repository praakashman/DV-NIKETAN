from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("", views.dashboard_home, name="dashboard_home"),
    path("student/", views.dashboard_student, name="dashboard_student"),
    path("teacher/", views.dashboard_teacher, name="dashboard_teacher"),
    path("staff/", views.dashboard_staff, name="dashboard_staff"),
    path("management/", views.dashboard_management, name="dashboard_management"),
    path("profile/", views.profile_view, name="profile"),
]
