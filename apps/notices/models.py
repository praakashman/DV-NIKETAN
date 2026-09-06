"""Notice management models."""
from django.db import models

from apps.core.utils import generate_unique_slug
from apps.core.validators import validate_document_file, validate_image_file


class Notice(models.Model):
    title = models.CharField(max_length=250)
    slug = models.SlugField(max_length=280, unique=True, blank=True)
    description = models.TextField()
    attachment = models.FileField(
        upload_to="notices/attachments/", blank=True, validators=[validate_document_file]
    )
    featured_image = models.FileField(upload_to="notices/images/", blank=True, validators=[validate_image_file])
    published_date = models.DateField(null=True, blank=True, help_text="Leave blank while drafting.")
    is_featured = models.BooleanField(default=False, help_text="Featured notices appear on the homepage.")
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-published_date", "-created_at"]
        indexes = [models.Index(fields=["is_published", "published_date"])]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = generate_unique_slug(self, self.title, Notice.objects)
        super().save(*args, **kwargs)

    @property
    def is_public(self):
        return self.is_published and self.published_date is not None
