"""Admissions models: editable page content + online applications."""
from django.db import models

from apps.core.validators import validate_document_file


class AdmissionInformation(models.Model):
    """Editable admission page content — the school fills in official facts."""

    section = models.CharField(
        max_length=30,
        choices=[
            ("info", "General information"),
            ("eligibility", "Eligibility"),
            ("documents", "Required documents"),
            ("dates", "Important dates"),
            ("process", "Application process"),
            ("fees", "Fee information"),
        ],
        unique=True,
    )
    body = models.TextField(help_text="Placeholder content — replace with official admission information.")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Admission Information"

    def __str__(self):
        return self.get_section_display()


class AdmissionFaq(models.Model):
    question = models.CharField(max_length=255)
    answer = models.TextField()
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order"]
        verbose_name = "Admission FAQ"
        verbose_name_plural = "Admission FAQs"

    def __str__(self):
        return self.question


class AdmissionApplication(models.Model):
    STATUS_PENDING = "pending"
    STATUS_REVIEW = "under_review"
    STATUS_APPROVED = "approved"
    STATUS_REJECTED = "rejected"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_REVIEW, "Under Review"),
        (STATUS_APPROVED, "Approved"),
        (STATUS_REJECTED, "Rejected"),
    ]
    GENDER_CHOICES = [("male", "Male"), ("female", "Female"), ("other", "Other")]

    reference_no = models.CharField(max_length=20, unique=True, editable=False)
    full_name = models.CharField(max_length=150)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    address = models.CharField(max_length=255)
    guardian_name = models.CharField(max_length=150)
    guardian_phone = models.CharField(max_length=32)
    email = models.EmailField(blank=True)
    class_applied = models.ForeignKey(
        "academics.SchoolClass", on_delete=models.PROTECT, related_name="applications"
    )
    previous_school = models.CharField(max_length=255, blank=True)
    documents = models.FileField(
        upload_to="admissions/documents/",
        blank=True,
        validators=[validate_document_file],
        help_text="Mark-sheet / birth certificate / photo (PDF or image, max 10 MB).",
    )
    message = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    status_note = models.CharField(max_length=255, blank=True, help_text="Internal note for the office.")
    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-submitted_at"]

    def __str__(self):
        return f"{self.reference_no} — {self.full_name}"

    def save(self, *args, **kwargs):
        if not self.reference_no:
            from django.utils import timezone

            prefix = timezone.localdate().strftime("DV%y%m")
            last = AdmissionApplication.objects.filter(reference_no__startswith=prefix).count()
            self.reference_no = f"{prefix}-{last + 1:04d}"
        super().save(*args, **kwargs)
