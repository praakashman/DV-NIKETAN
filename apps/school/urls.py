"""URL routes for school content. Includes /about/ and its sub-pages plus
top-level /teachers/ and /staff/ URLs for clean, SEO-friendly paths."""
from django.urls import path

from . import views

app_name = "school"

urlpatterns = [
    path("about/", views.AboutView.as_view(), name="about"),
    path("about/principal-message/", views.PrincipalMessageView.as_view(), name="principal_message"),
    path("about/mission/", views.MissionView.as_view(), name="mission"),
    path("about/vision/", views.VisionView.as_view(), name="vision"),
    path("about/history/", views.HistoryView.as_view(), name="history"),
    path("about/achievements/", views.AchievementsView.as_view(), name="achievements"),
    # People (top-level URLs per specification)
    path("teachers/", views.TeacherListView.as_view(), name="teacher_list"),
    path("teachers/<slug:slug>/", views.TeacherDetailView.as_view(), name="teacher_detail"),
    path("staff/", views.StaffListView.as_view(), name="staff_list"),
    path("staff/<slug:slug>/", views.StaffDetailView.as_view(), name="staff_detail"),
]
