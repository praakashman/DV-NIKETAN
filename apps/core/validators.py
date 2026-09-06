"""Shared application-level validators (file uploads etc.)."""
from django.core.exceptions import ValidationError

DOCUMENT_EXTENSIONS = {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".png", ".jpg", ".jpeg"}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
IMAGE_MAX_SIZE_MB = 5
DOCUMENT_MAX_SIZE_MB = 10


def _file_extension(upload):
    name = getattr(upload, "name", "") or ""
    dot = name.rfind(".")
    return name[dot:].lower() if dot != -1 else ""


def validate_document_file(upload):
    """Restrict uploads to whitelisted document types with a size cap."""
    ext = _file_extension(upload)
    if ext not in DOCUMENT_EXTENSIONS:
        raise ValidationError("Unsupported file type. Allowed: PDF, Word, Excel, PowerPoint, PNG or JPG.")
    if upload.size > DOCUMENT_MAX_SIZE_MB * 1024 * 1024:
        raise ValidationError(f"File too large. Maximum allowed size is {DOCUMENT_MAX_SIZE_MB} MB.")


def validate_image_file(upload):
    """Restrict uploads to web-safe image types with a size cap."""
    ext = _file_extension(upload)
    if ext not in IMAGE_EXTENSIONS:
        raise ValidationError("Unsupported image type. Allowed: JPG, PNG, WEBP or GIF.")
    if upload.size > IMAGE_MAX_SIZE_MB * 1024 * 1024:
        raise ValidationError(f"Image too large. Maximum allowed size is {IMAGE_MAX_SIZE_MB} MB.")
