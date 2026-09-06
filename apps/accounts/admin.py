"""UserProfile admin — administrators assign application roles here."""
from django.contrib import admin

from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Identity", {"fields": ("clerk_user_id", "user", "full_name", "email", "phone", "photo")}),
        (
            "Authorisation",
            {
                "fields": ("role",),
                "description": "New Clerk sign-ins start as 'Pending approval' and receive no dashboard access "
                "until you assign a role. Never grant a role without verifying the person.",
            },
        ),
        ("Timestamps", {"fields": ("created_at", "updated_at")}),
    )
    list_display = ("full_name", "email", "role", "clerk_user_id", "updated_at")
    list_filter = ("role",)
    search_fields = ("full_name", "email", "clerk_user_id")
    readonly_fields = ("created_at", "updated_at")
