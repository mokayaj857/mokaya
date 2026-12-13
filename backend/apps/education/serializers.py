from rest_framework import serializers

from apps.skills.models import Skill
from apps.skills.serializers import SkillSerializer

from .models import Certification, Education


class EducationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Education
        fields = [
            "id",
            "institution",
            "degree",
            "field_of_study",
            "location",
            "start_date",
            "end_date",
            "is_current",
            "grade",
            "description",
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
            raise serializers.ValidationError({"end_date": "Current education records must not set an end_date."})
        if start_date and end_date and end_date < start_date:
            raise serializers.ValidationError({"end_date": "end_date cannot be earlier than start_date."})
        return attrs


class CertificationSerializer(serializers.ModelSerializer):
    related_skills_detail = SkillSerializer(source="related_skills", many=True, read_only=True)
    related_skills = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Skill.objects.all(),
        required=False,
    )

    class Meta:
        model = Certification
        fields = [
            "id",
            "title",
            "issuer",
            "issue_date",
            "expiration_date",
            "credential_id",
            "credential_url",
            "related_skills",
            "related_skills_detail",
            "display_order",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate(self, attrs):
        issue_date = attrs.get("issue_date", getattr(self.instance, "issue_date", None))
        expiration_date = attrs.get("expiration_date", getattr(self.instance, "expiration_date", None))
        if issue_date and expiration_date and expiration_date < issue_date:
            raise serializers.ValidationError(
                {"expiration_date": "expiration_date cannot be earlier than issue_date."}
            )
        return attrs
