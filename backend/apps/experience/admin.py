from django.contrib import admin

from .models import Experience, Milestone, MilestoneLink


class MilestoneLinkInline(admin.TabularInline):
    model = MilestoneLink
    extra = 1
    fields = ("label", "url", "display_order")


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = (
        "role",
        "organization",
        "employment_type",
        "start_date",
        "end_date",
        "is_current",
        "display_order",
    )
    list_filter = ("employment_type", "is_current", "is_remote")
    list_editable = ("display_order",)
    search_fields = ("role", "organization", "summary", "location")
    filter_horizontal = ("skills",)
    readonly_fields = ("created_at", "updated_at")


@admin.register(Milestone)
class MilestoneAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "project_name",
        "organization",
        "badge",
        "domain",
        "date_label",
        "featured",
        "display_order",
    )
    list_filter = ("domain", "rank_tier", "featured")
    list_editable = ("featured", "display_order")
    search_fields = ("title", "project_name", "organization", "description")
    prepopulated_fields = {"slug": ("project_name",)}
    autocomplete_fields = ("related_project",)
    readonly_fields = ("created_at", "updated_at")
    inlines = [MilestoneLinkInline]
