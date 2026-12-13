from rest_framework import serializers

from apps.skills.models import Skill
from apps.skills.serializers import SkillSerializer

from .models import (
    Project,
    ProjectImage,
    ProjectInvariant,
    ProjectMetric,
    ProjectPillar,
)


class ProjectImageSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = ProjectImage
        fields = [
            "id",
            "project",
            "image",
            "image_url",
            "label",
            "alt_text",
            "is_primary",
            "display_order",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "image_url", "created_at", "updated_at"]

    def get_image_url(self, obj) -> str | None:
        if not obj.image:
            return None
        request = self.context.get("request")
        return request.build_absolute_uri(obj.image.url) if request else obj.image.url


class ProjectPillarSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectPillar
        fields = ["id", "step_number", "title", "description", "display_order"]
        read_only_fields = ["id"]


class ProjectMetricSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectMetric
        fields = ["id", "label", "value", "display_order"]
        read_only_fields = ["id"]


class ProjectInvariantSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectInvariant
        fields = ["id", "statement", "display_order"]
        read_only_fields = ["id"]


class ProjectListSerializer(serializers.ModelSerializer):
    images = ProjectImageSerializer(many=True, read_only=True)
    skills = SkillSerializer(many=True, read_only=True)

    class Meta:
        model = Project
        fields = [
            "id",
            "number",
            "slug",
            "title",
            "subtitle",
            "headline",
            "tagline",
            "description",
            "ecosystem",
            "badge",
            "category",
            "status",
            "status_label",
            "accent_color",
            "aspect_ratio",
            "is_portrait",
            "live_url",
            "github_url",
            "tech_tags",
            "skills",
            "images",
            "featured",
            "display_order",
        ]


class ProjectDetailSerializer(ProjectListSerializer):
    pillars = ProjectPillarSerializer(many=True, read_only=True)
    metrics = ProjectMetricSerializer(many=True, read_only=True)
    invariants = ProjectInvariantSerializer(many=True, read_only=True)

    class Meta(ProjectListSerializer.Meta):
        fields = ProjectListSerializer.Meta.fields + [
            "extended_narrative",
            "architecture",
            "pillars",
            "metrics",
            "invariants",
            "created_at",
            "updated_at",
        ]


class ProjectWriteSerializer(serializers.ModelSerializer):
    skills = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Skill.objects.all(),
        required=False,
    )

    class Meta:
        model = Project
        fields = [
            "id",
            "number",
            "slug",
            "title",
            "subtitle",
            "headline",
            "tagline",
            "description",
            "extended_narrative",
            "ecosystem",
            "badge",
            "category",
            "architecture",
            "status",
            "status_label",
            "accent_color",
            "aspect_ratio",
            "is_portrait",
            "live_url",
            "github_url",
            "skills",
            "tech_tags",
            "featured",
            "display_order",
        ]
        read_only_fields = ["id"]

    def validate(self, attrs):
        live_url = attrs.get("live_url", getattr(self.instance, "live_url", ""))
        github_url = attrs.get("github_url", getattr(self.instance, "github_url", ""))
        if not live_url and not github_url:
            raise serializers.ValidationError("Provide at least one of live_url or github_url.")
        return attrs
