"""Shared application-level validators (file uploads etc.)."""
from zipfile import BadZipFile, ZipFile

from PIL import Image
from django.core.exceptions import ValidationError

DOCUMENT_EXTENSIONS = {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".png", ".jpg", ".jpeg"}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
IMAGE_FORMATS = {
    ".jpg": "JPEG",
    ".jpeg": "JPEG",
    ".png": "PNG",
    ".webp": "WEBP",
    ".gif": "GIF",
}
IMAGE_MAX_SIZE_MB = 5
DOCUMENT_MAX_SIZE_MB = 10


def _file_extension(upload):
    name = getattr(upload, "name", "") or ""
    dot = name.rfind(".")
    return name[dot:].lower() if dot != -1 else ""


def _is_valid_image(upload, extension):
    try:
        with Image.open(upload) as image:
            if image.format != IMAGE_FORMATS[extension]:
                return False
            image.verify()
    except (Image.DecompressionBombError, OSError, SyntaxError, ValueError):
        return False
    finally:
        upload.seek(0)
    return True


def _has_office_content(upload, member):
    try:
        with ZipFile(upload) as archive:
            return member in archive.namelist()
    except (BadZipFile, OSError, ValueError):
        return False
    finally:
        upload.seek(0)


def validate_document_file(upload):
    """Restrict uploads to whitelisted document types with a size cap."""
    ext = _file_extension(upload)
    if ext not in DOCUMENT_EXTENSIONS:
        raise ValidationError("Unsupported file type. Allowed: PDF, Word, Excel, PowerPoint, PNG or JPG.")
    if upload.size > DOCUMENT_MAX_SIZE_MB * 1024 * 1024:
        raise ValidationError(f"File too large. Maximum allowed size is {DOCUMENT_MAX_SIZE_MB} MB.")
    if ext == ".pdf":
        upload.seek(0)
        valid_content = b"%PDF-" in upload.read(1024)
        upload.seek(0)
    elif ext in {".doc", ".xls", ".ppt"}:
        upload.seek(0)
        valid_content = upload.read(8) == b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"
        upload.seek(0)
    elif ext in {".docx", ".xlsx", ".pptx"}:
        office_members = {
            ".docx": "word/document.xml",
            ".xlsx": "xl/workbook.xml",
            ".pptx": "ppt/presentation.xml",
        }
        valid_content = _has_office_content(upload, office_members[ext])
    else:
        valid_content = _is_valid_image(upload, ext)
    if not valid_content:
        raise ValidationError("File content does not match the selected file type.")


def validate_image_file(upload):
    """Restrict uploads to web-safe image types with a size cap."""
    ext = _file_extension(upload)
    if ext not in IMAGE_EXTENSIONS:
        raise ValidationError("Unsupported image type. Allowed: JPG, PNG, WEBP or GIF.")
    if upload.size > IMAGE_MAX_SIZE_MB * 1024 * 1024:
        raise ValidationError(f"Image too large. Maximum allowed size is {IMAGE_MAX_SIZE_MB} MB.")
    if not _is_valid_image(upload, ext):
        raise ValidationError("Image content is invalid or does not match the selected file type.")
