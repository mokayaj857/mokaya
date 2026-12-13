from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q

from apps.base import TimeStampedModel, validate_string_list


class Experience(TimeStampedModel):
    """Professional software engineering roles and contract engagements."""

    class EmploymentType(models.TextChoices):
        FULL_TIME = "full_time", "Full-Time"
        CONTRACT = "contract", "Contract"
        FREELANCE = "freelance", "Freelance"
        INTERNSHIP = "internship", "Internship"
        OPEN_SOURCE = "open_source", "Open Source"

    role = models.CharField(max_length=140)
    organization = models.CharField(max_length=140)
    employment_type = models.CharField(
        max_length=20,
        choices=EmploymentType.choices,
        default=EmploymentType.FULL_TIME,
    )
    location = models.CharField(max_length=120, blank=True)
    is_remote = models.BooleanField(default=False)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    is_current = models.BooleanField(default=False)
    summary = models.TextField()
    highlights = models.JSONField(default=list, blank=True)
    skills = models.ManyToManyField(
        "skills.Skill",
        blank=True,
        related_name="experiences",
    )
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "-start_date"]
        constraints = [
            models.CheckConstraint(
                condition=Q(end_date__isnull=True) | Q(end_date__gte=F("start_date")),
                name="chk_experience_date_order",
            ),
            models.CheckConstraint(
                condition=~Q(is_current=True, end_date__isnull=False),
                name="chk_experience_current_no_end_date",
            ),
        ]
        indexes = [
            models.Index(fields=["display_order", "-start_date"], name="idx_exp_order_start"),
            models.Index(fields=["is_current"], name="idx_exp_current"),
        ]

    def clean(self):
        super().clean()
        if self.is_current and self.end_date is not None:
            raise ValidationError({"end_date": "Current roles must not set an end_date."})
        if self.end_date is not None and self.end_date < self.start_date:
            raise ValidationError({"end_date": "end_date cannot be earlier than start_date."})
        if self.highlights:
            validate_string_list(self.highlights, field_name="highlights")

    def __str__(self):
        return f"{self.role} at {self.organization}"


class Milestone(TimeStampedModel):
    """Hackathon victories, competition distinctions, and engineering awards."""

    class RankTier(models.TextChoices):
        GOLD = "gold", "Gold / Winner"
        SILVER = "silver", "Silver / Runner-up"
        ACCENT = "accent", "Special Award"

    class DomainChoices(models.TextChoices):
        CONNECTIVITY = "connectivity", "IoT & Connectivity"
        AI = "ai", "AI & Computer Vision"
        BLOCKCHAIN = "blockchain", "Blockchain & Web3"
        SYSTEMS = "systems", "Systems & Infrastructure"

    slug = models.SlugField(max_length=120, unique=True)
    title = models.CharField(max_length=180)
    project_name = models.CharField(max_length=160)
    related_project = models.ForeignKey(
        "projects.Project",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="milestones",
    )
    organization = models.CharField(max_length=160)
    badge = models.CharField(max_length=50)
    rank_tier = models.CharField(
        max_length=20,
        choices=RankTier.choices,
        default=RankTier.GOLD,
    )
    domain = models.CharField(
        max_length=30,
        choices=DomainChoices.choices,
        default=DomainChoices.BLOCKCHAIN,
    )
    date_label = models.CharField(max_length=60)
    awarded_date = models.DateField(null=True, blank=True)
    description = models.TextField()
    featured = models.BooleanField(default=False)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "-awarded_date", "id"]
        indexes = [
            models.Index(fields=["domain", "display_order"], name="idx_milestone_domain_order"),
            models.Index(fields=["featured"], name="idx_milestone_featured"),
        ]

    def __str__(self):
        return f"{self.badge}: {self.title}"


class MilestoneLink(TimeStampedModel):
    """External proof, announcement, or official winner page for a milestone."""

    milestone = models.ForeignKey(
        Milestone,
        on_delete=models.CASCADE,
        related_name="links",
    )
    label = models.CharField(max_length=80)
    url = models.URLField()
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["milestone", "url"],
                name="uniq_milestone_link_url",
            ),
        ]

    def __str__(self):
        return f"{self.milestone.project_name} - {self.label}"
