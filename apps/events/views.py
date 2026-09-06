"""Event public views: upcoming/past listing with pagination + detail."""
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from .models import Event


def event_list(request):
    """Published events, split into upcoming and past with search."""
    events = Event.objects.filter(is_published=True, event_date__isnull=False)
    query = request.GET.get("q", "").strip()
    if query:
        events = events.filter(Q(title__icontains=query) | Q(description__icontains=query))
    today = timezone.localdate()
    upcoming = events.filter(event_date__gte=today).order_by("event_date")
    past = events.filter(event_date__lt=today).order_by("-event_date")

    upcoming_page = Paginator(upcoming, 9).get_page(request.GET.get("page"))
    past_page = Paginator(past, 9).get_page(request.GET.get("past_page"))
    return render(
        request,
        "events/list.html",
        {
            "upcoming_page": upcoming_page,
            "past_page": past_page,
            "query": query,
        },
    )


def event_detail(request, slug):
    event = get_object_or_404(Event, slug=slug, is_published=True)
    upcoming = Event.objects.filter(is_published=True, event_date__gte=timezone.localdate()).exclude(pk=event.pk)[:4]
    return render(request, "events/detail.html", {"event": event, "upcoming_events": upcoming})
