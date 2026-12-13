import os

from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models
from PIL import Image, UnidentifiedImageError

HEX_COLOR_VALIDATOR = RegexValidator(
    regex=r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$",
    message="Enter a valid 3- or 6-digit hex color code (e.g. #3b82f6).",
)

MAX_IMAGE_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB
ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def validate_string_list(value, field_name="items"):
    """Validate that a JSONField stores a list of non-empty strings."""
    if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
        raise ValidationError({field_name: "Must be a list of non-empty strings."})


def validate_image_upload(file_obj):
    """Validate uploaded image size, file extension, and actual binary header integrity."""
    if file_obj is None:
        return

    if file_obj.size > MAX_IMAGE_UPLOAD_BYTES:
        raise ValidationError("Image file size must not exceed 5 MB.")

    ext = os.path.splitext(file_obj.name or "")[1].lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValidationError(
            f"Unsupported image extension '{ext}'. Allowed: {', '.join(sorted(ALLOWED_IMAGE_EXTENSIONS))}."
        )

    pos = file_obj.tell() if hasattr(file_obj, "tell") else None
    try:
        img = Image.open(file_obj)
        img.verify()
    except (UnidentifiedImageError, OSError, SyntaxError) as exc:
        raise ValidationError("Uploaded file is not a valid image.") from exc
    finally:
        if pos is not None and hasattr(file_obj, "seek"):
            file_obj.seek(pos)


class TimeStampedModel(models.Model):
    """Abstract base model providing creation and modification timestamps."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
