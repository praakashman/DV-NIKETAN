"""News public views: listing with search/pagination, detail with related."""
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from .models import News


def news_list(request):
    articles = News.objects.filter(is_published=True, published_date__isnull=False)
    query = request.GET.get("q", "").strip()
    if query:
        articles = articles.filter(
            Q(title__icontains=query) | Q(content__icontains=query) | Q(summary__icontains=query)
        )
    featured = articles.filter(is_featured=True).order_by("-published_date").first() if not query else None
    page = Paginator(articles.order_by("-published_date"), 9).get_page(request.GET.get("page"))
    return render(
        request,
        "news/list.html",
        {"page_obj": page, "articles": page.object_list, "query": query, "featured": featured},
    )


def news_detail(request, slug):
    article = get_object_or_404(News, slug=slug, is_published=True)
    related = News.objects.filter(is_published=True).exclude(pk=article.pk).order_by("-published_date")[:3]
    return render(request, "news/detail.html", {"article": article, "related_news": related})
