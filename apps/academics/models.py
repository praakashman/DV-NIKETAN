"""Academics models: programs, classes and subjects."""
from django.db import models

from apps.core.validators import validate_image_file


class Program(models.Model):
    """An academic stream offered by the school (editable placeholder)."""

    name = models.CharField(max_length=150, unique=True)
    slug = models.SlugField(max_length=180, unique=True, blank=True, allow_unicode=False)
    description = models.TextField(blank=True)
    image = models.FileField(upload_to="academics/", blank=True, validators=[validate_image_file])
    display_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["display_order", "name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        from django.utils.text import slugify

        if not self.slug:
            base = slugify(self.name)[:175] or "program"
            slug, i = base, 2
            while Program.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{i}"
                i += 1
            self.slug = slug
        super().save(*args, **kwargs)


class SchoolClass(models.Model):
    """A class level (e.g. Nursery, One, … Ten)."""

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    program = models.ForeignKey(Program, null=True, blank=True, on_delete=models.SET_NULL, related_name="classes")
    display_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Class"
        verbose_name_plural = "Classes"
        ordering = ["display_order", "name"]

    def __str__(self):
        return self.name


class Subject(models.Model):
    """A subject taught at the school."""

    name = models.CharField(max_length=150)
    code = models.CharField(max_length=30, blank=True)
    description = models.TextField(blank=True)
    program = models.ForeignKey(Program, null=True, blank=True, on_delete=models.SET_NULL, related_name="subjects")
    department = models.ForeignKey(
        "school.Department", null=True, blank=True, on_delete=models.SET_NULL, related_name="subjects_set"
    )
    display_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["display_order", "name"]
        constraints = [
            models.UniqueConstraint(fields=["name", "program"], name="unique_subject_per_program")
        ]

    def __str__(self):
        return f"{self.name}" + (f" ({self.code})" if self.code else "")
