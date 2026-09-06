"""Downloads views — listing by category and secure file download."""
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, render

from .models import Document


def document_list(request):
    docs = Document.objects.all()
    category = request.GET.get("category", "").strip()
    query = request.GET.get("q", "").strip()
    if category:
        docs = docs.filter(category=category)
    if query:
        from django.db.models import Q

        docs = docs.filter(Q(title__icontains=query) | Q(description__icontains=query))
    # Show the category the visitor picked first, then everything else.
    visible = docs.filter(is_public=True) | (docs.filter(is_public=False) if request.profile else docs.none())
    return render(
        request,
        "downloads/list.html",
        {
            "documents": visible,
            "categories": Document.CATEGORY_CHOICES,
            "active_category": category,
            "query": query,
        },
    )


def document_download(request, slug):
    """Stream the file; non-public documents require an authenticated profile."""
    from django.contrib import messages
    from django.shortcuts import redirect
    
    doc = get_object_or_404(Document, slug=slug)
    profile = getattr(request, "profile", None)
    user = getattr(request, "user", None)
    authenticated = bool(user and user.is_authenticated)
    if not doc.is_public and not (profile or authenticated):
        raise Http404("Document not found.")
    
    try:
        response = FileResponse(doc.file.open("rb"), as_attachment=True, filename=doc.file.name.split("/")[-1])
        Document.objects.filter(pk=doc.pk).update(download_count=doc.download_count + 1)
        return response
    except (FileNotFoundError, ValueError):
        messages.error(request, "The requested file is currently unavailable or missing from the server.")
        return redirect("downloads:list")
