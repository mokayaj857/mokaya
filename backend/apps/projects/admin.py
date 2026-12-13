from django.contrib import admin

from .models import (
    Project,
    ProjectImage,
    ProjectInvariant,
    ProjectMetric,
    ProjectPillar,
)


class ProjectImageInline(admin.TabularInline):
    model = ProjectImage
    extra = 1
    fields = ("image", "label", "alt_text", "is_primary", "display_order")


class ProjectPillarInline(admin.TabularInline):
    model = ProjectPillar
    extra = 1
    fields = ("step_number", "title", "description", "display_order")


class ProjectMetricInline(admin.TabularInline):
    model = ProjectMetric
    extra = 1
    fields = ("label", "value", "display_order")


class ProjectInvariantInline(admin.TabularInline):
    model = ProjectInvariant
    extra = 1
    fields = ("statement", "display_order")


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = (
        "number",
        "title",
        "ecosystem",
        "category",
        "status",
        "featured",
        "display_order",
    )
    list_filter = ("status", "featured", "category", "is_portrait")
    list_editable = ("featured", "display_order")
    search_fields = ("title", "subtitle", "ecosystem", "category", "description")
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ("skills",)
    readonly_fields = ("created_at", "updated_at")
    inlines = [
        ProjectImageInline,
        ProjectPillarInline,
        ProjectMetricInline,
        ProjectInvariantInline,
    ]


@admin.register(ProjectImage)
class ProjectImageAdmin(admin.ModelAdmin):
    list_display = ("project", "label", "is_primary", "display_order")
    list_filter = ("is_primary", "project")
    search_fields = ("project__title", "label", "alt_text")
    readonly_fields = ("created_at", "updated_at")
