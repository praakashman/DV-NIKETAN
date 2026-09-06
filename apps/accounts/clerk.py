"""Clerk session-token verification.

Flow (production, CLERK_ENABLED=True):
    Browser holds the Clerk `__session` cookie.
    This module verifies the signed JWT against Clerk's published JWKS
    (RS256) and returns the Clerk user id claim (`sub`).
    No role or privilege is ever read from the client — the role lives only
    in the Django UserProfile row.

Local development (CLERK_ENABLED=False):
    Django's session authentication provides request.user and the linked
    UserProfile, so dashboards and permissions can be exercised without
    external services.
"""
import logging
import time

import jwt
from jwt import PyJWKClient
from django.conf import settings

logger = logging.getLogger(__name__)

_jwk_client = None
_jwk_client_at = 0
JWKS_CACHE_SECONDS = 3600


def _get_jwk_client():
    """JWKS client with a process-level refresh interval."""
    global _jwk_client, _jwk_client_at
    now = time.time()
    if _jwk_client is None or now - _jwk_client_at > JWKS_CACHE_SECONDS:
        issuer = _issuer_url()
        _jwk_client = PyJWKClient(f"{issuer}/.well-known/jwks.json", cache_keys=True)
        _jwk_client_at = now
    return _jwk_client


def _issuer_url():
    """Clerk issuer base URL derived from CLERK_DOMAIN."""
    domain = settings.CLERK_DOMAIN
    if domain.startswith("http"):
        return domain.rstrip("/")
    return f"https://{domain}"


def verify_session_token(token):
    """Verify a Clerk session JWT. Returns the claims dict or None.

    Never raises: any verification failure returns None so the middleware
    can treat the request as anonymous.
    """
    try:
        signing_key = _get_jwk_client().get_signing_key_from_jwt(token)
        claims = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            issuer=_issuer_url(),
            options={"verify_aud": False},  # Clerk session tokens carry no aud claim
        )
        return claims
    except Exception as exc:  # noqa: BLE001 — any failure means "unauthenticated"
        logger.warning("Clerk session verification failed: %s", exc)
        return None


def extract_token_from_request(request):
    """Session cookie first, then Authorization: Bearer (for API clients)."""
    cookie = request.COOKIES.get("__session")
    if cookie:
        return cookie
    auth = request.headers.get("Authorization", "")
    if auth.lower().startswith("bearer "):
        return auth[7:].strip()
    return None
