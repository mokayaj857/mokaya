from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q

from apps.base import HEX_COLOR_VALIDATOR, TimeStampedModel


class SkillCategory(TimeStampedModel):
    """Logical grouping of engineering skills and technologies."""

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True)
    badge = models.CharField(max_length=60, blank=True)
    accent_color = models.CharField(
        max_length=7,
        default="#38bdf8",
        validators=[HEX_COLOR_VALIDATOR],
    )
    icon_name = models.CharField(max_length=50, blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Skill Category"
        verbose_name_plural = "Skill Categories"
        ordering = ["display_order", "name"]
        indexes = [
            models.Index(fields=["display_order"], name="idx_skillcat_order"),
        ]

    def __str__(self):
        return self.name


class Skill(TimeStampedModel):
    """Individual technical skill, framework, database, or protocol runtime."""

    category = models.ForeignKey(
        SkillCategory,
        on_delete=models.CASCADE,
        related_name="skills",
    )
    name = models.CharField(max_length=80)
    slug = models.SlugField(max_length=100, unique=True)
    role = models.CharField(max_length=160, blank=True)
    color = models.CharField(
        max_length=7,
        default="#ffffff",
        validators=[HEX_COLOR_VALIDATOR],
    )
    logo_key = models.CharField(max_length=60, blank=True)
    proficiency = models.PositiveSmallIntegerField(
        default=90,
        validators=[MinValueValidator(1), MaxValueValidator(100)],
    )
    is_featured = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["category__display_order", "display_order", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["category", "name"],
                name="uniq_skill_per_category",
            ),
            models.CheckConstraint(
                condition=Q(proficiency__gte=1, proficiency__lte=100),
                name="chk_skill_proficiency_range",
            ),
        ]
        indexes = [
            models.Index(fields=["category", "display_order"], name="idx_skill_cat_order"),
            models.Index(fields=["is_featured"], name="idx_skill_featured"),
        ]

    def __str__(self):
        return f"{self.name} ({self.category.name})"
