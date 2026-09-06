"""News admin."""
from django.contrib import admin

from .models import News


@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Content", {"fields": ("title", "slug", "summary", "content", "featured_image")}),
        ("Authorship", {"fields": ("author", "author_name")}),
        ("Publication", {"fields": ("published_date", "is_published", "is_featured")}),
    )
    list_display = ("title", "published_date", "author_name", "is_published", "is_featured")
    list_filter = ("is_published", "is_featured")
    search_fields = ("title", "content", "summary")
    prepopulated_fields = {"slug": ("title",)}
    date_hierarchy = "published_date"
    readonly_fields = ("created_at", "updated_at")
    actions = ["publish", "unpublish"]

    @admin.action(description="Publish selected articles (sets today as publish date if empty)")
    def publish(self, request, queryset):
        from django.utils import timezone

        for article in queryset:
            if not article.published_date:
                article.published_date = timezone.localdate()
            article.is_published = True
            article.save()
        self.message_user(request, f"{queryset.count()} article(s) published.")

    @admin.action(description="Unpublish selected articles")
    def unpublish(self, request, queryset):
        queryset.update(is_published=False)
        self.message_user(request, f"{queryset.count()} article(s) unpublished.")
