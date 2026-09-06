"""Event management models."""
from django.db import models

from apps.core.utils import generate_unique_slug
from apps.core.validators import validate_image_file


class Event(models.Model):
    title = models.CharField(max_length=250)
    slug = models.SlugField(max_length=280, unique=True, blank=True)
    description = models.TextField()
    event_date = models.DateField(null=True, blank=True)
    start_time = models.TimeField(null=True, blank=True)
    end_time = models.TimeField(null=True, blank=True)
    location = models.CharField(max_length=255, blank=True)
    featured_image = models.FileField(upload_to="events/", blank=True, validators=[validate_image_file])
    registration_required = models.BooleanField(default=False)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-event_date", "-created_at"]
        indexes = [models.Index(fields=["is_published", "event_date"])]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = generate_unique_slug(self, self.title, Event.objects)
        super().save(*args, **kwargs)

    @property
    def is_past(self):
        from django.utils import timezone

        return self.event_date and self.event_date < timezone.localdate()
