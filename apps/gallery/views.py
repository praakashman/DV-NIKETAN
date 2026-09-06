"""Gallery public views: album grid and album detail with lightbox data."""
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from .models import GalleryAlbum, GalleryImage


def gallery_list(request):
    albums = GalleryAlbum.objects.filter(is_published=True).prefetch_related("images")
    page = Paginator(albums, 9).get_page(request.GET.get("page"))
    return render(request, "gallery/list.html", {"page_obj": page, "albums": page.object_list})


def album_detail(request, slug):
    album = get_object_or_404(GalleryAlbum, slug=slug, is_published=True)
    images = album.images.all()
    other_albums = GalleryAlbum.objects.filter(is_published=True).exclude(pk=album.pk)[:6]
    return render(
        request,
        "gallery/detail.html",
        {"album": album, "images": images, "other_albums": other_albums},
    )
