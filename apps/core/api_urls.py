"""API URL registry — mounted at /api/."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.accounts.api_views import (
    EventViewSet,
    GalleryAlbumViewSet,
    MeAPIView,
    NewsViewSet,
    NoticeViewSet,
    ProfileAPIView,
    StudentDocumentsAPIView,
    TeacherListAPIView,
)

router = DefaultRouter()
router.register("notices", NoticeViewSet, basename="api-notices")
router.register("events", EventViewSet, basename="api-events")
router.register("news", NewsViewSet, basename="api-news")
router.register("gallery", GalleryAlbumViewSet, basename="api-gallery")

urlpatterns = [
    path("", include(router.urls)),
    path("teachers/", TeacherListAPIView.as_view(), name="api-teachers"),
    path("me/", MeAPIView.as_view(), name="api-me"),
    path("profile/", ProfileAPIView.as_view(), name="api-profile"),
    path("student/documents/", StudentDocumentsAPIView.as_view(), name="api-student-documents"),
]
