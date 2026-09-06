"""Authentication & dashboard views.

Login:
  * Clerk mode — the template mounts Clerk's <sign-in> component; the session
    cookie is verified by ProfileMiddleware on the next request.
  * Development mode — Django's standard login form is used so the dashboards
    can be demonstrated without Clerk credentials.

Dashboards are role-guarded on the backend by apps.accounts.permissions.
"""
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import redirect, render

from apps.downloads.models import Document
from apps.events.models import Event
from apps.notices.models import Notice
from apps.admissions.models import AdmissionApplication
from apps.contact.models import ContactMessage
from apps.news.models import News
from apps.gallery.models import GalleryAlbum
from apps.school.models import Teacher

from .models import UserProfile
from .permissions import profile_required, role_required
from django.utils import timezone


def dev_login_view(request):
    """Sign-in page. With Clerk configured this template loads Clerk JS."""
    if getattr(request, "profile", None) and request.profile.is_approved:
        return redirect("accounts:dashboard_home")
    if not settings_clerk_enabled():
        next_url = request.GET.get("next") or request.POST.get("next") or ""
        if request.method == "POST":
            username = request.POST.get("username", "").strip()
            password = request.POST.get("password", "")
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {user.get_full_name() or user.username}.")
                if next_url and next_url.startswith("/"):
                    return redirect(next_url)
                return redirect("accounts:dashboard_home")
            messages.error(request, "Invalid username or password.")
        return render(request, "accounts/login.html", {"next": next_url})
    # Clerk mode: template renders the Clerk sign-in component.
    return render(request, "accounts/login.html", {"clerk_enabled": True})


def settings_clerk_enabled():
    from django.conf import settings

    return settings.CLERK_ENABLED


def dev_logout_view(request):
    """Sign out of both the local session and (client-side) Clerk."""
    logout(request)
    response = redirect("core:home")
    messages.success(request, "You have been signed out.")
    return response


# ----------------------------------------------------------------------
# Dashboards
# ----------------------------------------------------------------------
@profile_required
def dashboard_home(request):
    """Single /dashboard/ entry that routes by backend-verified role."""
    profile = request.profile
    if not profile.is_approved:
        return render(request, "accounts/pending.html", {"profile": profile})
    return redirect(profile.dashboard_url_name)


@role_required(UserProfile.ROLE_STUDENT)
def dashboard_student(request):
    upcoming = Event.objects.filter(is_published=True, event_date__gte=timezone.localdate()).order_by("event_date")[:4]
    return render(
        request,
        "accounts/dashboard_student.html",
        {
            "profile": request.profile,
            "notices": Notice.objects.filter(is_published=True)[:5],
            "events": upcoming,
            "documents": Document.objects.filter(is_public=True)[:6],
        },
    )


@role_required(UserProfile.ROLE_TEACHER)
def dashboard_teacher(request):
    teacher = Teacher.objects.filter(email__iexact=request.profile.email).first() if request.profile.email else None
    return render(
        request,
        "accounts/dashboard_teacher.html",
        {
            "profile": request.profile,
            "teacher_record": teacher,
            "notices": Notice.objects.filter(is_published=True)[:5],
            "documents": Document.objects.all()[:6],
        },
    )


@role_required(UserProfile.ROLE_STAFF)
def dashboard_staff(request):
    return render(
        request,
        "accounts/dashboard_staff.html",
        {
            "profile": request.profile,
            "notices": Notice.objects.filter(is_published=True)[:5],
            "documents": Document.objects.all()[:6],
        },
    )


@role_required(UserProfile.ROLE_PRINCIPAL, UserProfile.ROLE_ADMIN)
def dashboard_management(request):
    """Content overview + admission review + simple statistics."""
    stats = {
        "notices": Notice.objects.count(),
        "events": Event.objects.count(),
        "news": News.objects.count(),
        "albums": GalleryAlbum.objects.count(),
        "teachers": Teacher.objects.count(),
        "messages_unread": ContactMessage.objects.filter(is_read=False).count(),
        "applications_pending": AdmissionApplication.objects.filter(status=AdmissionApplication.STATUS_PENDING).count(),
    }
    return render(
        request,
        "accounts/dashboard_management.html",
        {
            "profile": request.profile,
            "stats": stats,
            "applications": AdmissionApplication.objects.order_by("-submitted_at")[:8],
            "messages": ContactMessage.objects.order_by("-created_at")[:8],
        },
    )


@profile_required
def profile_view(request):
    """Allow the signed-in user to update phone number and photo only."""
    profile = request.profile
    if request.method == "POST":
        phone = request.POST.get("phone", "").strip()
        photo = request.FILES.get("photo")
        if phone:
            digits = "".join(ch for ch in phone if ch.isdigit())
            if 7 <= len(digits) <= 15:
                profile.phone = phone
            else:
                messages.error(request, "Enter a valid phone number (7–15 digits).")
                return redirect("accounts:profile")
        if photo:
            if photo.size > 5 * 1024 * 1024:
                messages.error(request, "Photo too large — maximum size is 5 MB.")
                return redirect("accounts:profile")
            profile.photo = photo
        profile.save()
        messages.success(request, "Profile updated.")
        return redirect("accounts:profile")
    return render(request, "accounts/profile.html", {"profile": profile})
