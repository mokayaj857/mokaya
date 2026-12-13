from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q

from apps.base import (
    HEX_COLOR_VALIDATOR,
    TimeStampedModel,
    validate_image_upload,
    validate_string_list,
)


class Project(TimeStampedModel):
    """Portfolio production project or decentralized protocol application."""

    class StatusChoices(models.TextChoices):
        LIVE = "live", "Live"
        IN_DEVELOPMENT = "in_dev", "In Development"
        ARCHIVED = "archived", "Archived"

    number = models.CharField(max_length=10)
    slug = models.SlugField(max_length=100, unique=True)
    title = models.CharField(max_length=120, unique=True)
    subtitle = models.CharField(max_length=220)
    headline = models.CharField(max_length=220, blank=True)
    tagline = models.CharField(max_length=255, blank=True)
    description = models.TextField()
    extended_narrative = models.TextField(blank=True)
    ecosystem = models.CharField(max_length=120)
    badge = models.CharField(max_length=80, blank=True)
    category = models.CharField(max_length=100)
    architecture = models.CharField(max_length=255, blank=True)
    status = models.CharField(
        max_length=20,
        choices=StatusChoices.choices,
        default=StatusChoices.LIVE,
    )
    status_label = models.CharField(max_length=60, default="Live Protocol")
    accent_color = models.CharField(
        max_length=7,
        default="#3b82f6",
        validators=[HEX_COLOR_VALIDATOR],
    )
    aspect_ratio = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        default=Decimal("1.78"),
        validators=[MinValueValidator(Decimal("0.20")), MaxValueValidator(Decimal("5.00"))],
    )
    is_portrait = models.BooleanField(default=False)
    live_url = models.URLField(blank=True)
    github_url = models.URLField(blank=True)
    skills = models.ManyToManyField(
        "skills.Skill",
        blank=True,
        related_name="projects",
    )
    tech_tags = models.JSONField(default=list, blank=True)
    featured = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "number", "title"]
        constraints = [
            models.UniqueConstraint(fields=["number"], name="uniq_project_number"),
            models.CheckConstraint(
                condition=Q(aspect_ratio__gt=0),
                name="chk_project_positive_aspect_ratio",
            ),
        ]
        indexes = [
            models.Index(fields=["featured", "display_order"], name="idx_project_featured_order"),
            models.Index(fields=["category"], name="idx_project_category"),
            models.Index(fields=["status"], name="idx_project_status"),
        ]

    def clean(self):
        super().clean()
        if not self.live_url and not self.github_url:
            raise ValidationError("Provide at least one of live_url or github_url.")
        if self.tech_tags:
            validate_string_list(self.tech_tags, field_name="tech_tags")

    def __str__(self):
        return f"{self.number}. {self.title}"


class ProjectImage(TimeStampedModel):
    """Interface screenshot or visual showcase asset for a portfolio project."""

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="images",
    )
    image = models.ImageField(
        upload_to="projects/%Y/%m/",
        validators=[validate_image_upload],
    )
    label = models.CharField(max_length=120, default="Platform Interface")
    alt_text = models.CharField(max_length=200, blank=True)
    is_primary = models.BooleanField(default=False)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["-is_primary", "display_order", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["project"],
                condition=Q(is_primary=True),
                name="uniq_primary_image_per_project",
            ),
        ]
        indexes = [
            models.Index(fields=["project", "display_order"], name="idx_projimg_proj_order"),
        ]

    def __str__(self):
        return f"{self.project.title} - {self.label}"


class ProjectPillar(TimeStampedModel):
    """Numbered architectural or workflow step for a portfolio project."""

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="pillars",
    )
    step_number = models.CharField(max_length=10)
    title = models.CharField(max_length=120)
    description = models.TextField()
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "step_number", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["project", "step_number"],
                name="uniq_pillar_step_per_project",
            ),
        ]

    def __str__(self):
        return f"{self.project.title} [{self.step_number}] {self.title}"


class ProjectMetric(TimeStampedModel):
    """Key technical metric or protocol parameter belonging to a project."""

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="metrics",
    )
    label = models.CharField(max_length=80)
    value = models.CharField(max_length=80)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["project", "label"],
                name="uniq_metric_label_per_project",
            ),
        ]

    def __str__(self):
        return f"{self.project.title}: {self.label} = {self.value}"


class ProjectInvariant(TimeStampedModel):
    """Core security or protocol invariant guaranteed by a project."""

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="invariants",
    )
    statement = models.TextField()
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "id"]

    def __str__(self):
        return f"{self.project.title} Invariant #{self.display_order}"
