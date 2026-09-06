"""Event admin."""
from django.contrib import admin

from .models import Event


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Content", {"fields": ("title", "slug", "description", "featured_image")}),
        ("Schedule & venue", {"fields": ("event_date", "start_time", "end_time", "location")}),
        ("Publication", {"fields": ("registration_required", "is_published")}),
    )
    list_display = ("title", "event_date", "start_time", "location", "is_published")
    list_filter = ("is_published", "registration_required")
    search_fields = ("title", "description", "location")
    prepopulated_fields = {"slug": ("title",)}
    date_hierarchy = "event_date"
    readonly_fields = ("created_at", "updated_at")
    actions = ["publish", "unpublish"]

    @admin.action(description="Publish selected events")
    def publish(self, request, queryset):
        queryset.update(is_published=True)
        self.message_user(request, f"{queryset.count()} event(s) published.")

    @admin.action(description="Unpublish selected events")
    def unpublish(self, request, queryset):
        queryset.update(is_published=False)
        self.message_user(request, f"{queryset.count()} event(s) unpublished.")
