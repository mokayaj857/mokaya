from django.utils.html import strip_tags
from rest_framework import serializers

from .models import ContactMessage, SocialChannel


class ContactSubmissionSerializer(serializers.ModelSerializer):
    """Public contact form submission serializer with anti-spam honeypot validation."""

    website = serializers.CharField(
        write_only=True,
        required=False,
        allow_blank=True,
        help_text="Spam trap honeypot field; leave blank.",
    )

    class Meta:
        model = ContactMessage
        fields = [
            "id",
            "name",
            "email",
            "subject",
            "message",
            "website",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def validate_website(self, value):
        if value and value.strip():
            raise serializers.ValidationError("Spam submission rejected.")
        return ""

    def validate_name(self, value):
        cleaned = strip_tags(value).strip()
        if len(cleaned) < 2:
            raise serializers.ValidationError("Name must contain at least 2 characters.")
        return cleaned

    def validate_email(self, value):
        return value.strip().lower()

    def validate_subject(self, value):
        return strip_tags(value).strip()

    def validate_message(self, value):
        cleaned = strip_tags(value).strip()
        if len(cleaned) < 10:
            raise serializers.ValidationError("Message must contain at least 10 characters.")
        return cleaned

    def create(self, validated_data):
        validated_data.pop("website", None)
        return super().create(validated_data)


class ContactAdminSerializer(serializers.ModelSerializer):
    """Administrative serializer exposing full metadata and moderation status."""

    class Meta:
        model = ContactMessage
        fields = [
            "id",
            "name",
            "email",
            "subject",
            "message",
            "status",
            "ip_address",
            "user_agent",
            "replied_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "ip_address", "user_agent", "created_at", "updated_at"]


class SocialChannelSerializer(serializers.ModelSerializer):
    class Meta:
        model = SocialChannel
        fields = [
            "id",
            "platform",
            "handle",
            "url",
            "is_active",
            "display_order",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
