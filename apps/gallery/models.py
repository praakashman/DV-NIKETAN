"""Gallery models — album based architecture."""
from django.db import models

from apps.core.utils import generate_unique_slug
from apps.core.validators import validate_image_file


class GalleryAlbum(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=230, unique=True, blank=True)
    description = models.TextField(blank=True)
    cover_image = models.FileField(upload_to="gallery/covers/", blank=True, validators=[validate_image_file])
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = generate_unique_slug(self, self.title, GalleryAlbum.objects)
        super().save(*args, **kwargs)


class GalleryImage(models.Model):
    album = models.ForeignKey(GalleryAlbum, on_delete=models.CASCADE, related_name="images")
    image = models.FileField(upload_to="gallery/images/", validators=[validate_image_file])
    caption = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return self.caption or f"Image in {self.album.title}"
