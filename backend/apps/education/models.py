from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q

from apps.base import TimeStampedModel


class Education(TimeStampedModel):
    """Academic degrees, diplomas, and formal engineering programs."""

    institution = models.CharField(max_length=180)
    degree = models.CharField(max_length=160)
    field_of_study = models.CharField(max_length=160, blank=True)
    location = models.CharField(max_length=120, blank=True)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    is_current = models.BooleanField(default=False)
    grade = models.CharField(max_length=60, blank=True)
    description = models.TextField(blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Education"
        verbose_name_plural = "Education"
        ordering = ["display_order", "-start_date"]
        constraints = [
            models.CheckConstraint(
                condition=Q(end_date__isnull=True) | Q(end_date__gte=F("start_date")),
                name="chk_education_date_order",
            ),
            models.CheckConstraint(
                condition=~Q(is_current=True, end_date__isnull=False),
                name="chk_education_current_no_end_date",
            ),
        ]
        indexes = [
            models.Index(fields=["display_order", "-start_date"], name="idx_edu_order_start"),
        ]

    def clean(self):
        super().clean()
        if self.is_current and self.end_date is not None:
            raise ValidationError({"end_date": "Current education records must not set an end_date."})
        if self.end_date is not None and self.end_date < self.start_date:
            raise ValidationError({"end_date": "end_date cannot be earlier than start_date."})

    def __str__(self):
        return f"{self.degree} - {self.institution}"


class Certification(TimeStampedModel):
    """Verified technical certifications and fellowship credentials."""

    title = models.CharField(max_length=180)
    issuer = models.CharField(max_length=160)
    issue_date = models.DateField()
    expiration_date = models.DateField(null=True, blank=True)
    credential_id = models.CharField(max_length=120, blank=True)
    credential_url = models.URLField(blank=True)
    related_skills = models.ManyToManyField(
        "skills.Skill",
        blank=True,
        related_name="certifications",
    )
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "-issue_date"]
        constraints = [
            models.CheckConstraint(
                condition=Q(expiration_date__isnull=True) | Q(expiration_date__gte=F("issue_date")),
                name="chk_certification_expiry_order",
            ),
        ]
        indexes = [
            models.Index(fields=["display_order", "-issue_date"], name="idx_cert_order_issue"),
        ]

    def clean(self):
        super().clean()
        if self.expiration_date is not None and self.expiration_date < self.issue_date:
            raise ValidationError({"expiration_date": "expiration_date cannot be earlier than issue_date."})

    def __str__(self):
        return f"{self.title} ({self.issuer})"
