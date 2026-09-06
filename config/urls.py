"""Root URL configuration for the DV Niketan School website."""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path
from django.views.generic import TemplateView

from apps.core.sitemaps import SITEMAPS
from apps.accounts.views import dev_login_view, dev_logout_view

admin.site.site_header = "DV Niketan School — Administration"
admin.site.site_title = "DV Niketan Admin"
admin.site.index_title = "Website Content Management"
admin.site.login_template = "accounts/login.html" if not settings.CLERK_ENABLED else None

urlpatterns = [
    path("", include("apps.core.urls")),          # home, search, sitemap, robots
    path("", include("apps.school.urls")),        # about/*, teachers, staff
    path("academics/", include("apps.academics.urls")),
    path("notices/", include("apps.notices.urls")),
    path("events/", include("apps.events.urls")),
    path("news/", include("apps.news.urls")),
    path("gallery/", include("apps.gallery.urls")),
    path("downloads/", include("apps.downloads.urls")),
    path("admission/", include("apps.admissions.urls")),
    path("contact/", include("apps.contact.urls")),
    path("dashboard/", include("apps.accounts.urls")),
    path("api/", include("apps.core.api_urls")),
    # Authentication
    path("login/", dev_login_view, name="login"),
    path("logout/", dev_logout_view, name="logout"),
    # Django Admin CMS
    path(settings.ADMIN_URL, admin.site.urls),
    # SEO
    path("sitemap.xml", sitemap, {"sitemaps": SITEMAPS}, name="django.contrib.sitemaps.views.sitemap"),
    path(
        "robots.txt",
        TemplateView.as_view(template_name="robots.txt", content_type="text/plain"),
        name="robots",
    ),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler403 = "apps.core.views.error_403"
handler404 = "apps.core.views.error_404"
handler500 = "apps.core.views.error_500"
