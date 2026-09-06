"""Notice admin with publishing controls."""
from django.contrib import admin
from django.utils import timezone

from .models import Notice


@admin.register(Notice)
class NoticeAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Content", {"fields": ("title", "slug", "description", "featured_image", "attachment")}),
        (
            "Publication",
            {
                "fields": ("published_date", "is_published", "is_featured"),
                "description": "A notice becomes public when it is marked published AND has a published date.",
            },
        ),
    )
    list_display = ("title", "published_date", "is_published", "is_featured", "has_attachment")
    list_filter = ("is_published", "is_featured")
    search_fields = ("title", "description")
    prepopulated_fields = {"slug": ("title",)}
    date_hierarchy = "published_date"
    readonly_fields = ("created_at", "updated_at")
    actions = ["publish", "unpublish"]

    @admin.display(boolean=True, description="Attachment")
    def has_attachment(self, obj):
        return bool(obj.attachment)

    @admin.action(description="Publish selected notices (sets today as publish date if empty)")
    def publish(self, request, queryset):
        for notice in queryset:
            if not notice.published_date:
                notice.published_date = timezone.localdate()
            notice.is_published = True
            notice.save()
        self.message_user(request, f"{queryset.count()} notice(s) published.")

    @admin.action(description="Unpublish selected notices")
    def unpublish(self, request, queryset):
        queryset.update(is_published=False)
        self.message_user(request, f"{queryset.count()} notice(s) unpublished.")
