"""DRF serializers for the news API."""
from rest_framework import serializers

from .models import News


class NewsSerializer(serializers.ModelSerializer):
    display_author = serializers.CharField(read_only=True)

    class Meta:
        model = News
        fields = ["id", "title", "slug", "summary", "content", "featured_image", "display_author", "published_date"]
