from django.urls import path

from . import views

app_name = "academics"

urlpatterns = [
    path("", views.AcademicsView.as_view(), name="academics"),
    path("programs/", views.ProgramListView.as_view(), name="programs"),
    path("classes/", views.ClassListView.as_view(), name="classes"),
    path("subjects/", views.SubjectListView.as_view(), name="subjects"),
]
