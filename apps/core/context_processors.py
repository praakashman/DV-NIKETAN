"""Template context processors — make editable site-wide content available
in every template without hard-coding anything in the HTML."""
from datetime import date

from apps.school.models import SchoolProfile, SiteSettings, SocialLink


def site_context(request):
    """Expose school profile, site settings and social links to all templates."""
    return {
        "school": SchoolProfile.get_active(),
        "site_settings": SiteSettings.get_active(),
        "social_links": SocialLink.objects.filter(is_active=True).order_by("order"),
        "current_year": date.today().year,
    }
