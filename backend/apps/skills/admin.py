from django.contrib import admin

from .models import Skill, SkillCategory


class SkillInline(admin.TabularInline):
    model = Skill
    extra = 1
    fields = ("name", "slug", "role", "color", "proficiency", "is_featured", "display_order")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(SkillCategory)
class SkillCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "badge", "accent_color", "display_order")
    list_editable = ("display_order",)
    search_fields = ("name", "badge")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [SkillInline]
    readonly_fields = ("created_at", "updated_at")


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "role", "proficiency", "is_featured", "display_order")
    list_filter = ("category", "is_featured")
    list_editable = ("proficiency", "is_featured", "display_order")
    search_fields = ("name", "role", "category__name")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("created_at", "updated_at")
