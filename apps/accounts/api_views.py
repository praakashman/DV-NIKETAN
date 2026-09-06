"""Read-only public API endpoints + protected profile/me endpoints."""
from rest_framework import generics, permissions, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.downloads.api import DocumentSerializer
from apps.downloads.models import Document
from apps.events.api import EventSerializer
from apps.events.models import Event
from apps.gallery.api import GalleryAlbumSerializer
from apps.gallery.models import GalleryAlbum
from apps.news.api import NewsSerializer
from apps.news.models import News
from apps.notices.api import NoticeSerializer
from apps.notices.models import Notice
from apps.school.models import Teacher

from .api import ClerkAuthentication, IsProfileAuthenticated
from .models import UserProfile


class NoticeViewSet(viewsets.ReadOnlyModelViewSet):
    """GET /api/notices/ and /api/notices/<id>/"""

    queryset = Notice.objects.filter(is_published=True, published_date__isnull=False)
    serializer_class = NoticeSerializer


class EventViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Event.objects.filter(is_published=True)
    serializer_class = EventSerializer


class NewsViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = News.objects.filter(is_published=True, published_date__isnull=False)
    serializer_class = NewsSerializer


class GalleryAlbumViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = GalleryAlbum.objects.filter(is_published=True)
    serializer_class = GalleryAlbumSerializer

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        for album in self.queryset:
            album.image_count = album.images.count()
        return ctx


from rest_framework import serializers  # noqa: E402


class TeacherSerializer(serializers.ModelSerializer):
    department = serializers.CharField(source="department.name", default=None, read_only=True)

    class Meta:
        model = Teacher
        fields = ["id", "name", "slug", "designation", "department", "qualification", "photo"]


class TeacherListAPIView(generics.ListAPIView):
    queryset = Teacher.objects.active().select_related("department")
    serializer_class = TeacherSerializer


class MeAPIView(APIView):
    """GET /api/me/ — the signed-in person's own profile (protected)."""

    authentication_classes = [ClerkAuthentication]
    permission_classes = [IsProfileAuthenticated]

    def get(self, request):
        profile = request.profile
        return Response(
            {
                "clerk_user_id": profile.clerk_user_id,
                "full_name": profile.full_name,
                "email": profile.email,
                "phone": profile.phone,
                "role": profile.role,
                "photo": request.build_absolute_uri(profile.photo.url) if profile.photo else None,
            }
        )


class ProfileAPIView(APIView):
    """GET/PATCH /api/profile/ — same as /api/me/ but PATCH allows phone update."""

    authentication_classes = [ClerkAuthentication]
    permission_classes = [IsProfileAuthenticated]

    def get(self, request):
        profile = request.profile
        return Response({"full_name": profile.full_name, "email": profile.email, "phone": profile.phone})

    def patch(self, request):
        profile = request.profile
        phone = (request.data or {}).get("phone", "").strip()
        if phone:
            digits = "".join(ch for ch in phone if ch.isdigit())
            if not (7 <= len(digits) <= 15):
                return Response({"detail": "Invalid phone number."}, status=400)
            profile.phone = phone
            profile.save()
        return Response({"full_name": profile.full_name, "email": profile.email, "phone": profile.phone})


class StudentDocumentsAPIView(APIView):
    """GET /api/student/documents/ — protected starter endpoint demonstrating
    the pattern for future results/attendance/assignments/routine APIs."""

    authentication_classes = [ClerkAuthentication]
    permission_classes = [IsProfileAuthenticated]

    def get(self, request):
        docs = Document.objects.filter(is_public=True)[:20]
        return Response(DocumentSerializer(docs, many=True).data)
