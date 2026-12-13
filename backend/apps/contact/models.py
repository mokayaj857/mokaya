from django.core.exceptions import ValidationError
from django.core.validators import MinLengthValidator
from django.db import models
from django.utils import timezone

from apps.base import TimeStampedModel


class ContactMessage(TimeStampedModel):
    """Inbound inquiry submitted via the portfolio contact endpoint."""

    class MessageStatus(models.TextChoices):
        NEW = "new", "New"
        READ = "read", "Read"
        REPLIED = "replied", "Replied"
        ARCHIVED = "archived", "Archived"

    name = models.CharField(max_length=120, validators=[MinLengthValidator(2)])
    email = models.EmailField()
    subject = models.CharField(max_length=180, blank=True)
    message = models.TextField(validators=[MinLengthValidator(10)])
    status = models.CharField(
        max_length=20,
        choices=MessageStatus.choices,
        default=MessageStatus.NEW,
    )
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=300, blank=True)
    replied_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "-created_at"], name="idx_contact_status_created"),
            models.Index(fields=["email"], name="idx_contact_email"),
        ]

    def clean(self):
        super().clean()
        if self.status == self.MessageStatus.REPLIED and self.replied_at is None:
            self.replied_at = timezone.now()
        if self.status == self.MessageStatus.NEW and self.replied_at is not None:
            raise ValidationError({"replied_at": "New messages cannot have a replied_at timestamp."})

    def __str__(self):
        return f"{self.name} <{self.email}> [{self.get_status_display()}]"


class SocialChannel(TimeStampedModel):
    """External social or direct communication channel displayed on the portfolio."""

    platform = models.CharField(max_length=50, unique=True)
    handle = models.CharField(max_length=120)
    url = models.URLField()
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "platform"]
        indexes = [
            models.Index(fields=["is_active", "display_order"], name="idx_social_active_order"),
        ]

    def __str__(self):
        return f"{self.platform} ({self.handle})"
