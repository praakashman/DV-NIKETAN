"""News/blog models."""
from django.conf import settings
from django.db import models

from apps.core.utils import generate_unique_slug
from apps.core.validators import validate_image_file


class News(models.Model):
    title = models.CharField(max_length=250)
    slug = models.SlugField(max_length=280, unique=True, blank=True)
    content = models.TextField()
    summary = models.CharField(max_length=300, blank=True, help_text="Short teaser used in listings.")
    featured_image = models.FileField(upload_to="news/", blank=True, validators=[validate_image_file])
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="news_items"
    )
    author_name = models.CharField(max_length=150, blank=True, help_text="Shown when no admin user is linked.")
    published_date = models.DateField(null=True, blank=True)
    is_featured = models.BooleanField(default=False)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "News Article"
        verbose_name_plural = "News Articles"
        ordering = ["-published_date", "-created_at"]
        indexes = [models.Index(fields=["is_published", "published_date"])]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = generate_unique_slug(self, self.title, News.objects)
        super().save(*args, **kwargs)

    @property
    def display_author(self):
        if self.author and self.author.get_full_name():
            return self.author.get_full_name()
        return self.author_name or "DV Niketan School"
