"""Profile middleware — resolves request.profile on every request.

Priority:
  1. Clerk session token (production authentication).
  2. Local Django session user (development convenience only).

Security invariants:
  * The role is ALWAYS read from the UserProfile row in the database.
  * A first-time Clerk sign-in creates a 'pending' profile: no dashboard
    access and no privileges until an administrator assigns a role.
"""
import logging

from django.conf import settings

from .clerk import extract_token_from_request, verify_session_token
from .models import UserProfile

logger = logging.getLogger(__name__)


class ProfileMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.profile = None
        request.clerk_user_id = None

        if getattr(request, "user", None) and request.user.is_authenticated and request.user.is_superuser:
            # Django Admin superuser also gets a full profile for convenience.
            request.profile, _ = UserProfile.objects.get_or_create(
                user=request.user,
                defaults={
                    "full_name": request.user.get_full_name() or request.user.username,
                    "email": request.user.email,
                    "role": UserProfile.ROLE_ADMIN,
                },
            )

        if settings.CLERK_ENABLED:
            token = extract_token_from_request(request)
            if token:
                claims = verify_session_token(token)
                if claims and claims.get("sub"):
                    request.clerk_user_id = claims["sub"]
                    request.profile = self._profile_for_clerk_user(claims)

        # Local development fallback (only when Clerk is not configured).
        if request.profile is None and not settings.CLERK_ENABLED:
            user = getattr(request, "user", None)
            if user is not None and user.is_authenticated:
                profile = UserProfile.objects.filter(user=user).first()
                if profile is None:
                    profile, _ = UserProfile.objects.get_or_create(
                        user=user,
                        defaults={
                            "full_name": user.get_full_name() or user.username,
                            "email": user.email,
                            "role": UserProfile.ROLE_PRINCIPAL if user.is_staff else UserProfile.ROLE_PENDING,
                        },
                    )
                request.profile = profile

        return self.get_response(request)

    @staticmethod
    def _profile_for_clerk_user(claims):
        clerk_id = claims["sub"]
        profile = UserProfile.objects.filter(clerk_user_id=clerk_id).first()
        if profile:
            return profile
        # First sign-in: create a PENDING profile. Email is taken from the
        # verified token claims (never from an untrusted request body).
        email = ""
        if isinstance(claims.get("email"), str):
            email = claims["email"]
        profile = UserProfile.objects.create(
            clerk_user_id=clerk_id,
            full_name=claims.get("name") or claims.get("username") or email or "New user",
            email=email,
            role=UserProfile.ROLE_PENDING,
        )
        logger.info("Created pending profile for Clerk user %s", clerk_id)
        return profile
