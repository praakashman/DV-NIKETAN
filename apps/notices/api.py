"""DRF serializers for the notices API."""
from rest_framework import serializers

from .models import Notice


class NoticeSerializer(serializers.ModelSerializer):
    attachment = serializers.FileField(read_only=True)

    class Meta:
        model = Notice
        fields = [
            "id", "title", "slug", "description", "featured_image", "attachment",
            "published_date", "is_featured",
        ]
