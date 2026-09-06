"""Notice public views: list with search + pagination, and detail."""
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from .models import Notice


def notice_list(request):
    """Published notices with optional search and 10-per-page pagination."""
    notices = Notice.objects.filter(is_published=True, published_date__isnull=False)
    query = request.GET.get("q", "").strip()
    if query:
        notices = notices.filter(Q(title__icontains=query) | Q(description__icontains=query))
    notices = notices.order_by("-published_date", "-created_at")
    featured = notices.filter(is_featured=True).first() if not query else None
    paginator = Paginator(notices, 10)
    page = paginator.get_page(request.GET.get("page"))
    return render(
        request,
        "notices/list.html",
        {"page_obj": page, "notices": page.object_list, "query": query, "featured": featured},
    )


def notice_detail(request, slug):
    notice = get_object_or_404(Notice, slug=slug, is_published=True)
    related = Notice.objects.filter(is_published=True).exclude(pk=notice.pk)[:4]
    return render(request, "notices/detail.html", {"notice": notice, "related_notices": related})
