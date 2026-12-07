import logging
import sys
import traceback

from django.core.signals import got_request_exception
from django.dispatch import receiver

logger = logging.getLogger(__name__)


@receiver(got_request_exception, dispatch_uid="apps.core.log_request_exception")
def log_request_exception(sender, request, **kwargs):
    exception_type, _, exception_traceback = sys.exc_info()
    route = getattr(getattr(request, "resolver_match", None), "route", None) or "unresolved"
    frames = traceback.extract_tb(exception_traceback) if exception_traceback else []
    stack = " > ".join(f"{frame.name}:{frame.lineno}" for frame in frames[-8:])

    logger.error(
        "Unhandled request exception: route=%s exception_type=%s frames=%s",
        route,
        exception_type.__name__ if exception_type else "Unknown",
        stack or "unavailable",
    )
