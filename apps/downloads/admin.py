"""Downloads admin."""
from django.contrib import admin

from .models import Document


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Document", {"fields": ("title", "slug", "description", "category", "file")}),
        ("Access", {"fields": ("published_date", "is_public")}),
    )
    list_display = ("title", "category", "published_date", "is_public", "download_count")
    list_filter = ("category", "is_public")
    search_fields = ("title", "description")
    prepopulated_fields = {"slug": ("title",)}
    date_hierarchy = "published_date"
    readonly_fields = ("download_count", "created_at", "updated_at")
