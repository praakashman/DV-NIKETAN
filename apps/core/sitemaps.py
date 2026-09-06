"""XML sitemap — static pages plus all published content URLs."""
from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from apps.academics.models import Program
from apps.events.models import Event
from apps.gallery.models import GalleryAlbum
from apps.news.models import News
from apps.notices.models import Notice
from apps.school.models import Teacher


class StaticViewSitemap(Sitemap):
    priority, changefreq = 0.7, "weekly"

    def items(self):
        return [
            "core:home",
            "school:about",
            "school:principal_message",
            "school:mission",
            "school:vision",
            "school:history",
            "school:achievements",
            "academics:academics",
            "academics:programs",
            "academics:classes",
            "academics:subjects",
            "school:teacher_list",
            "school:staff_list",
            "notices:list",
            "events:list",
            "news:list",
            "gallery:list",
            "downloads:list",
            "admissions:info",
            "admissions:apply",
            "contact:contact",
        ]

    def location(self, item):
        return reverse(item)


class NoticeSitemap(Sitemap):
    changefreq, priority = "weekly", 0.6

    def items(self):
        return Notice.objects.filter(is_published=True, published_date__isnull=False)

    def location(self, obj):
        return reverse("notices:detail", args=[obj.slug])

    def lastmod(self, obj):
        return obj.updated_at


class NewsSitemap(Sitemap):
    changefreq, priority = "weekly", 0.6

    def items(self):
        return News.objects.filter(is_published=True, published_date__isnull=False)

    def location(self, obj):
        return reverse("news:detail", args=[obj.slug])

    def lastmod(self, obj):
        return obj.updated_at


class EventSitemap(Sitemap):
    changefreq, priority = "monthly", 0.5

    def items(self):
        return Event.objects.filter(is_published=True)

    def location(self, obj):
        return reverse("events:detail", args=[obj.slug])


class TeacherSitemap(Sitemap):
    changefreq, priority = "monthly", 0.4

    def items(self):
        return Teacher.objects.active()

    def location(self, obj):
        return reverse("school:teacher_detail", args=[obj.slug])


class ProgramSitemap(Sitemap):
    changefreq, priority = "monthly", 0.5

    def items(self):
        return Program.objects.filter(is_active=True)

    def location(self, obj):
        return reverse("academics:programs")


class AlbumSitemap(Sitemap):
    changefreq, priority = "monthly", 0.5

    def items(self):
        return GalleryAlbum.objects.filter(is_published=True)

    def location(self, obj):
        return reverse("gallery:album", args=[obj.slug])


SITEMAPS = {
    "static": StaticViewSitemap,
    "notices": NoticeSitemap,
    "news": NewsSitemap,
    "events": EventSitemap,
    "teachers": TeacherSitemap,
    "programs": ProgramSitemap,
    "albums": AlbumSitemap,
}
