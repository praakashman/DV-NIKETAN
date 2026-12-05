"""Core views: dynamic homepage, site search and custom error pages."""
from itertools import chain

from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import render
from django.template.loader import render_to_string
from django.utils import timezone

from apps.academics.models import Program
from apps.downloads.models import Document
from apps.events.models import Event
from apps.gallery.models import GalleryAlbum
from apps.news.models import News
from apps.notices.models import Notice
from apps.school.models import (
    Achievement,
    ContactInformation,
    Infrastructure,
    MissionVision,
    PrincipalMessage,
    Teacher,
)


def home(request):
    """Dynamic homepage — every section is driven by the database so the
    school updates content from Django Admin without touching code."""
    today = timezone.localdate()
    context = {
        "principal_message": PrincipalMessage.objects.filter(is_active=True).order_by("-updated_at").first(),
        "mission": MissionVision.objects.filter(kind=MissionVision.KIND_MISSION, is_active=True).first(),
        "vision": MissionVision.objects.filter(kind=MissionVision.KIND_VISION, is_active=True).first(),
        "programs": Program.objects.filter(is_active=True)[:4],
        "infrastructures": Infrastructure.objects.filter(is_active=True)[:6],
        "achievements": Achievement.objects.filter(is_active=True)[:4],
        "teachers": Teacher.objects.active()[:4],
        "latest_notices": Notice.objects.filter(is_published=True)[:4],
        "upcoming_events": Event.objects.filter(is_published=True, event_date__gte=today).order_by("event_date")[:3],
        "latest_news": News.objects.filter(is_published=True)[:3],
        "albums": GalleryAlbum.objects.filter(is_published=True)[:6],
        "contact_blocks": ContactInformation.objects.filter(is_active=True)[:1],
    }
    return render(request, "home/home.html", context)


def search(request):
    """Unified site search across notices, news, events, documents and
    teachers using only ORM icontains queries (no raw SQL)."""
    query = request.GET.get("q", "").strip()
    results, grouped = [], {}
    if query:
        notice_qs = Notice.objects.filter(
            Q(title__icontains=query) | Q(description__icontains=query), is_published=True
        )[:10]
        news_qs = News.objects.filter(
            Q(title__icontains=query) | Q(content__icontains=query) | Q(summary__icontains=query),
            is_published=True,
        )[:10]
        event_qs = Event.objects.filter(
            Q(title__icontains=query) | Q(description__icontains=query), is_published=True
        )[:10]
        doc_qs = Document.objects.filter(Q(title__icontains=query) | Q(description__icontains=query), is_public=True)[
            :10
        ]
        teacher_qs = Teacher.objects.active().filter(
            Q(name__icontains=query) | Q(designation__icontains=query) | Q(qualification__icontains=query)
        )[:10]
        grouped = {
            "Notices": notice_qs,
            "News": news_qs,
            "Events": event_qs,
            "Documents": doc_qs,
            "Teachers": teacher_qs,
        }
        tagged = []
        for kind, qs in grouped.items():
            for item in qs:
                tagged.append((kind, item))
        results = sorted(
            tagged,
            key=lambda pair: getattr(pair[1], "published_date", None)
            or getattr(pair[1], "event_date", None)
            or timezone.localdate(),
            reverse=True,
        )
    page = Paginator(results, 10).get_page(request.GET.get("page"))
    return render(
        request,
        "search/results.html",
        {"query": query, "page_obj": page, "results": page.object_list, "grouped": grouped},
    )


def error_403(request, exception=None):
    return HttpResponse(render_to_string("errors/403.html", {"request": request}), status=403)


def error_404(request, exception=None):
    return HttpResponse(render_to_string("errors/404.html", {"request": request}), status=404)


def error_500(request):
    return HttpResponse(render_to_string("errors/500.html", {"request": request}), status=500)
