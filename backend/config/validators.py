import re

from django.conf import settings
from django.core.exceptions import ValidationError

SESSION_KEY_PATTERN = re.compile(r"^[a-zA-Z0-9_-]{8,64}$")

ALLOWED_IMAGE_CONTENT_TYPES = frozenset(
    {"image/jpeg", "image/png", "image/gif", "image/webp"},
)


def validate_session_key(value: str) -> str:
    if not SESSION_KEY_PATTERN.match(value):
        raise ValidationError(
            "Session id must be 8–64 characters (letters, numbers, underscore, hyphen).",
        )
    return value


def validate_uploaded_image(image) -> None:
    if not image:
        return
    max_bytes = getattr(settings, "MAX_UPLOAD_IMAGE_BYTES", 5 * 1024 * 1024)
    if image.size > max_bytes:
        raise ValidationError(
            f"Image must be smaller than {max_bytes // (1024 * 1024)} MB.",
        )
    content_type = getattr(image, "content_type", None)
    if content_type and content_type not in ALLOWED_IMAGE_CONTENT_TYPES:
        raise ValidationError(f"Unsupported image type: {content_type}.")
