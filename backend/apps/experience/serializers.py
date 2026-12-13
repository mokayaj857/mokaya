from rest_framework import serializers

from apps.skills.models import Skill
from apps.skills.serializers import SkillSerializer

from .models import Experience, Milestone, MilestoneLink


class ExperienceSerializer(serializers.ModelSerializer):
    skills_detail = SkillSerializer(source="skills", many=True, read_only=True)
    skills = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Skill.objects.all(),
        required=False,
    )

    class Meta:
        model = Experience
        fields = [
            "id",
            "role",
            "organization",
            "employment_type",
            "location",
            "is_remote",
            "start_date",
            "end_date",
            "is_current",
            "summary",
            "highlights",
            "skills",
            "skills_detail",
            "display_order",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate(self, attrs):
        is_current = attrs.get("is_current", getattr(self.instance, "is_current", False))
        start_date = attrs.get("start_date", getattr(self.instance, "start_date", None))
        end_date = attrs.get("end_date", getattr(self.instance, "end_date", None))
        if is_current and end_date is not None:
            raise serializers.ValidationError({"end_date": "Current roles must not set an end_date."})
        if start_date and end_date and end_date < start_date:
            raise serializers.ValidationError({"end_date": "end_date cannot be earlier than start_date."})
        return attrs


class MilestoneLinkSerializer(serializers.ModelSerializer):
    class Meta:
        model = MilestoneLink
        fields = ["id", "label", "url", "display_order"]
        read_only_fields = ["id"]


class MilestoneSerializer(serializers.ModelSerializer):
    links = MilestoneLinkSerializer(many=True, read_only=True)
    related_project_slug = serializers.CharField(
        source="related_project.slug",
        read_only=True,
        default=None,
    )

    class Meta:
        model = Milestone
        fields = [
            "id",
            "slug",
            "title",
            "project_name",
            "related_project",
            "related_project_slug",
            "organization",
            "badge",
            "rank_tier",
            "domain",
            "date_label",
            "awarded_date",
            "description",
            "featured",
            "display_order",
            "links",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
