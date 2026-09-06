"""Role-based authorization helpers — every check happens here on the
backend; roles sent from the browser are never trusted."""
from functools import wraps

from django.contrib import messages
from django.shortcuts import redirect

from .models import UserProfile


def profile_required(view):
    """Require any resolved profile (Clerk token or local session)."""

    @wraps(view)
    def _wrapped(request, *args, **kwargs):
        if not getattr(request, "profile", None):
            messages.info(request, "Please sign in to continue.")
            return redirect("login")
        return view(request, *args, **kwargs)

    return _wrapped


def role_required(*roles):
    """Require the resolved profile to hold one of the given backend roles."""

    def decorator(view):
        @wraps(view)
        def _wrapped(request, *args, **kwargs):
            profile = getattr(request, "profile", None)
            if profile is None:
                messages.info(request, "Please sign in to continue.")
                return redirect("login")
            if profile.role not in roles:
                messages.error(request, "You are not authorised to view that page.")
                return redirect("accounts:dashboard_home")
            return view(request, *args, **kwargs)

        return _wrapped

    return decorator


def staff_or_management(view):
    """Convenience: staff, principal or admin roles."""
    return role_required(UserProfile.ROLE_STAFF, UserProfile.ROLE_PRINCIPAL, UserProfile.ROLE_ADMIN)(view)
