"""Admissions admin — application review workflow."""
from django.contrib import admin
from django.utils.html import format_html

from .models import AdmissionApplication, AdmissionFaq, AdmissionInformation


@admin.register(AdmissionInformation)
class AdmissionInformationAdmin(admin.ModelAdmin):
    list_display = ("section", "updated_at")
    readonly_fields = ("updated_at",)


@admin.register(AdmissionFaq)
class AdmissionFaqAdmin(admin.ModelAdmin):
    list_display = ("question", "order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("question", "answer")
    ordering = ("order",)


@admin.register(AdmissionApplication)
class AdmissionApplicationAdmin(admin.ModelAdmin):
    fieldsets = (
        (
            "Applicant",
            {
                "fields": (
                    "reference_no",
                    "full_name",
                    "date_of_birth",
                    "gender",
                    "address",
                    "class_applied",
                    "previous_school",
                )
            },
        ),
        ("Guardian & contact", {"fields": ("guardian_name", "guardian_phone", "email")}),
        ("Submission", {"fields": ("documents", "message")}),
        (
            "Review",
            {
                "fields": ("status", "status_note"),
                "description": "Status changes are recorded automatically with the submission timestamp.",
            },
        ),
    )
    list_display = (
        "reference_no",
        "full_name",
        "class_applied",
        "guardian_phone",
        "status_badge",
        "submitted_at",
    )
    list_filter = ("status", "class_applied", "gender", "submitted_at")
    search_fields = ("reference_no", "full_name", "guardian_name", "guardian_phone", "email")
    readonly_fields = ("reference_no", "submitted_at", "updated_at")
    date_hierarchy = "submitted_at"
    list_per_page = 25
    actions = ["mark_review", "mark_approved", "mark_rejected"]

    @admin.display(description="Status")
    def status_badge(self, obj):
        colors = {
            "pending": "#b45309",
            "under_review": "#1d4ed8",
            "approved": "#15803d",
            "rejected": "#b91c1c",
        }
        return format_html(
            '<span style="color:{};font-weight:600">{}</span>',
            colors.get(obj.status, "#333"),
            obj.get_status_display(),
        )

    @admin.action(description="Mark as Under Review")
    def mark_review(self, request, queryset):
        queryset.update(status=AdmissionApplication.STATUS_REVIEW)

    @admin.action(description="Mark as Approved")
    def mark_approved(self, request, queryset):
        queryset.update(status=AdmissionApplication.STATUS_APPROVED)

    @admin.action(description="Mark as Rejected")
    def mark_rejected(self, request, queryset):
        queryset.update(status=AdmissionApplication.STATUS_REJECTED)
