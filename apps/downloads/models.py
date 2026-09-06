"""Downloads module — public document repository with categories."""
from django.db import models

from apps.core.utils import generate_unique_slug
from apps.core.validators import validate_document_file


class Document(models.Model):
    CATEGORY_ADMISSION = "admission"
    CATEGORY_EXAM = "exam"
    CATEGORY_ROUTINE = "routine"
    CATEGORY_FORMS = "forms"
    CATEGORY_NOTICES = "notices"
    CATEGORY_ACADEMIC = "academic"
    CATEGORY_OTHER = "other"
    CATEGORY_CHOICES = [
        (CATEGORY_ADMISSION, "Admission"),
        (CATEGORY_EXAM, "Exam"),
        (CATEGORY_ROUTINE, "Routine"),
        (CATEGORY_FORMS, "Forms"),
        (CATEGORY_NOTICES, "Notices"),
        (CATEGORY_ACADEMIC, "Academic"),
        (CATEGORY_OTHER, "Other"),
    ]

    title = models.CharField(max_length=250)
    slug = models.SlugField(max_length=280, unique=True, blank=True)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default=CATEGORY_OTHER)
    file = models.FileField(upload_to="documents/", validators=[validate_document_file])
    published_date = models.DateField(null=True, blank=True)
    is_public = models.BooleanField(
        default=True, help_text="Public documents are downloadable by anyone; others require sign-in."
    )
    download_count = models.PositiveIntegerField(default=0, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-published_date", "-created_at"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = generate_unique_slug(self, self.title, Document.objects)
        super().save(*args, **kwargs)
