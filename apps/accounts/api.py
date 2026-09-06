"""DRF authentication class backed by Clerk session/Bearer tokens."""
from rest_framework import authentication, permissions

from .clerk import extract_token_from_request, verify_session_token
from .middleware import ProfileMiddleware
from .models import UserProfile


class ClerkAuthentication(authentication.BaseAuthentication):
    """Authenticate DRF requests via Clerk JWT (cookie or Bearer header),
    falling back to the local Django session in development mode."""

    def authenticate(self, request):
        profile = getattr(request, "profile", None)
        if profile is None:
            token = extract_token_from_request(request)
            if token:
                claims = verify_session_token(token)
                if claims and claims.get("sub"):
                    profile = ProfileMiddleware._profile_for_clerk_user(claims)
        if profile is None:
            return None  # anonymous — permission classes decide
        return (profile, None)  # request.user is the UserProfile itself

    def authenticate_header(self, request):
        return "Bearer"


class IsProfileAuthenticated(permissions.BasePermission):
    """Allow only requests resolved to an approved UserProfile."""

    message = "Authentication with an approved profile is required."

    def has_permission(self, request, view):
        profile = getattr(request, "user", None)
        return isinstance(profile, UserProfile) and profile.is_approved
