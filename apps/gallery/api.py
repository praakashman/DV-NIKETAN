"""DRF serializers for the gallery API."""
from rest_framework import serializers

from .models import GalleryAlbum


class GalleryAlbumSerializer(serializers.ModelSerializer):
    image_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = GalleryAlbum
        fields = ["id", "title", "slug", "description", "cover_image", "image_count"]
