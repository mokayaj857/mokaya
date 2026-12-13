from django.contrib import admin

from .models import Certification, Education


@admin.register(Education)
class EducationAdmin(admin.ModelAdmin):
    list_display = (
        "degree",
        "institution",
        "field_of_study",
        "start_date",
        "end_date",
        "is_current",
        "display_order",
    )
    list_filter = ("is_current",)
    list_editable = ("display_order",)
    search_fields = ("institution", "degree", "field_of_study")
    readonly_fields = ("created_at", "updated_at")


@admin.register(Certification)
class CertificationAdmin(admin.ModelAdmin):
    list_display = ("title", "issuer", "issue_date", "expiration_date", "display_order")
    list_editable = ("display_order",)
    search_fields = ("title", "issuer", "credential_id")
    filter_horizontal = ("related_skills",)
    readonly_fields = ("created_at", "updated_at")
