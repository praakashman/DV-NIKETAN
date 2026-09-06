"""Contact page view with per-IP rate limiting (anti-spam)."""
import logging

from django.conf import settings
from django.contrib import messages
from django.core.cache import cache
from django.shortcuts import render

from apps.school.models import ContactInformation

from .forms import ContactForm
from .models import ContactMessage

logger = logging.getLogger(__name__)


def _client_ip(request):
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


def contact_view(request):
    """Contact page: renders info blocks and handles the message form."""
    if request.method == "POST":
        ip = _client_ip(request)
        cache_key = f"contact_rl_{ip}"
        recent = cache.get(cache_key, 0)
        limit = settings.CONTACT_MESSAGE_HOURLY_LIMIT
        if recent >= limit:
            messages.warning(
                request,
                "You have reached the message limit for this hour. Please try again later.",
            )
            return render(request, "contact/contact.html", {"form": ContactForm()})

        form = ContactForm(request.POST)
        if form.is_valid():
            msg = form.save(commit=False)
            msg.ip_address = ip
            msg.save()
            cache.set(cache_key, recent + 1, 3600)
            logger.info("Contact message #%s received from %s", msg.pk, ip)
            messages.success(
                request, "Thank you for reaching out. The school office will reply as soon as possible."
            )
            form = ContactForm()
        else:
            messages.error(request, "Please correct the errors below and try again.")
    else:
        form = ContactForm()
    return render(
        request,
        "contact/contact.html",
        {"form": form, "contact_blocks": ContactInformation.objects.filter(is_active=True)},
    )
