"""Shared model utilities."""


def generate_unique_slug(instance, source_text, queryset=None):
    """Produce a unique slug from source_text, excluding the instance itself."""
    from django.utils.text import slugify

    base = slugify(source_text)[:175] or "item"
    slug, i = base, 2
    qs = queryset.exclude(pk=instance.pk)
    while qs.filter(slug=slug).exists():
        slug = f"{base}-{i}"
        i += 1
    return slug
