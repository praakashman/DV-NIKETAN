"""Admin configuration for school content — organised for a non-technical
school administrator with search, filters and slug prepopulation."""
from django.contrib import admin

from .models import (
    Achievement,
    ContactInformation,
    Department,
    Infrastructure,
    MissionVision,
    PrincipalMessage,
    SchoolProfile,
    SiteSettings,
    SocialLink,
    Staff,
    Teacher,
)


@admin.register(SchoolProfile)
class SchoolProfileAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Identity", {"fields": ("name", "tagline", "logo", "cover_image", "description", "about_summary", "history")}),
        ("Contact", {"fields": ("address", "phone", "secondary_phone", "email", "website")}),
        ("Extras", {"fields": ("established_year", "map_embed_url")}),
        ("Visibility", {"fields": ("is_active",)}),
    )
    list_display = ("name", "phone", "email", "is_active")
    readonly_fields = ("created_at", "updated_at")

    def has_add_permission(self, request):
        # Single-row model: prevent duplicates once one active profile exists.
        return not SchoolProfile.objects.filter(is_active=True).exists()


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        ("SEO", {"fields": ("meta_description", "og_image")}),
        ("Footer", {"fields": ("footer_about", "footer_copyright")}),
        ("Admission banner", {"fields": ("admission_open", "admission_banner_text")}),
        ("Visibility", {"fields": ("is_active",)}),
    )
    list_display = ("admission_open", "is_active")

    def has_add_permission(self, request):
        return not SiteSettings.objects.filter(is_active=True).exists()


@admin.register(PrincipalMessage)
class PrincipalMessageAdmin(admin.ModelAdmin):
    list_display = ("person_name", "designation", "is_active")
    list_filter = ("is_active",)
    readonly_fields = ("created_at", "updated_at")


@admin.register(MissionVision)
class MissionVisionAdmin(admin.ModelAdmin):
    list_display = ("title", "kind", "order", "is_active")
    list_filter = ("kind", "is_active")
    search_fields = ("title", "body")
    ordering = ("kind", "order")


@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ("title", "year", "order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("title", "description")
    ordering = ("order", "-year")


@admin.register(Infrastructure)
class InfrastructureAdmin(admin.ModelAdmin):
    list_display = ("title", "order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("title", "description")
    ordering = ("order",)


@admin.register(SocialLink)
class SocialLinkAdmin(admin.ModelAdmin):
    list_display = ("label", "platform", "url", "order", "is_active")
    list_filter = ("platform", "is_active")
    ordering = ("order",)


@admin.register(ContactInformation)
class ContactInformationAdmin(admin.ModelAdmin):
    list_display = ("label", "phone", "email", "is_active")
    list_filter = ("is_active",)


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name", "is_active")
    search_fields = ("name",)


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Basic information", {"fields": ("name", "slug", "photo", "designation", "department", "display_order")}),
        ("Details", {"fields": ("qualification", "experience", "bio", "subjects")}),
        (
            "Contact (optional)",
            {
                "fields": ("email", "phone", "show_email_publicly", "show_phone_publicly"),
                "description": "Contact details stay private unless you explicitly publish them.",
            },
        ),
        ("Status", {"fields": ("is_active",)}),
    )
    list_display = ("name", "designation", "department", "display_order", "is_active")
    list_filter = ("department", "is_active")
    search_fields = ("name", "designation", "qualification", "bio")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("created_at", "updated_at")
    filter_horizontal = ("subjects",)


@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Basic information", {"fields": ("name", "slug", "photo", "position", "department", "display_order")}),
        ("Details", {"fields": ("qualification", "bio")}),
        ("Status", {"fields": ("is_active",)}),
    )
    list_display = ("name", "position", "department", "display_order", "is_active")
    list_filter = ("department", "is_active")
    search_fields = ("name", "position", "bio")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("created_at", "updated_at")
