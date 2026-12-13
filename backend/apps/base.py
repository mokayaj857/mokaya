from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models

HEX_COLOR_VALIDATOR = RegexValidator(
    regex=r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$",
    message="Enter a valid 3- or 6-digit hex color code (e.g. #3b82f6).",
)


def validate_string_list(value, field_name="items"):
    """Validate that a JSONField stores a list of non-empty strings."""
    if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
        raise ValidationError({field_name: "Must be a list of non-empty strings."})


class TimeStampedModel(models.Model):
    """Abstract base model providing creation and modification timestamps."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
