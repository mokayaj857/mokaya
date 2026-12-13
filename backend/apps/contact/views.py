from drf_spectacular.utils import OpenApiParameter, OpenApiTypes, extend_schema, extend_schema_view
from rest_framework import viewsets
from rest_framework.filters import OrderingFilter, SearchFilter

from apps.permissions import ContactSubmissionPermission, IsAdminOrReadOnly
from apps.throttling import ContactBurstThrottle, ContactSustainedThrottle

from .models import ContactMessage, SocialChannel
from .serializers import (
    ContactAdminSerializer,
    ContactSubmissionSerializer,
    SocialChannelSerializer,
)


def _extract_client_ip(request):
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


@extend_schema_view(
    create=extend_schema(
        tags=["Contact"],
        summary="Submit a portfolio contact inquiry",
        description="Public rate-limited endpoint (`5/min`, `20/hr`) with honeypot spam filtering.",
        request=ContactSubmissionSerializer,
        responses={201: ContactSubmissionSerializer},
    ),
    list=extend_schema(
        tags=["Contact"],
        summary="List submitted contact inquiries (Admin only)",
        parameters=[
            OpenApiParameter("status", OpenApiTypes.STR, description="Filter by status: new, read, replied, archived"),
        ],
    ),
    retrieve=extend_schema(tags=["Contact"], summary="Retrieve inquiry details (Admin only)"),
    update=extend_schema(tags=["Contact"], summary="Update inquiry (Admin only)"),
    partial_update=extend_schema(tags=["Contact"], summary="Update inquiry status (Admin only)"),
    destroy=extend_schema(tags=["Contact"], summary="Delete inquiry (Admin only)"),
)
class ContactMessageViewSet(viewsets.ModelViewSet):
    permission_classes = [ContactSubmissionPermission]
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["name", "email", "subject", "message"]
    ordering_fields = ["created_at", "status"]

    def get_throttles(self):
        if self.action == "create":
            return [ContactBurstThrottle(), ContactSustainedThrottle()]
        return super().get_throttles()

    def get_serializer_class(self):
        if self.action == "create":
            return ContactSubmissionSerializer
        return ContactAdminSerializer

    def get_queryset(self):
        qs = ContactMessage.objects.order_by("-created_at")
        status_param = self.request.query_params.get("status")
        if status_param:
            qs = qs.filter(status=status_param)
        return qs

    def perform_create(self, serializer):
        serializer.save(
            ip_address=_extract_client_ip(self.request),
            user_agent=(self.request.META.get("HTTP_USER_AGENT") or "")[:300],
        )


@extend_schema_view(
    list=extend_schema(tags=["Contact"], summary="List active social channels"),
    retrieve=extend_schema(tags=["Contact"], summary="Retrieve a social channel"),
    create=extend_schema(tags=["Contact"], summary="Create a social channel (Admin)"),
    update=extend_schema(tags=["Contact"], summary="Update a social channel (Admin)"),
    partial_update=extend_schema(tags=["Contact"], summary="Partially update a social channel (Admin)"),
    destroy=extend_schema(tags=["Contact"], summary="Delete a social channel (Admin)"),
)
class SocialChannelViewSet(viewsets.ModelViewSet):
    serializer_class = SocialChannelSerializer
    permission_classes = [IsAdminOrReadOnly]
    pagination_class = None
    filter_backends = [OrderingFilter]
    ordering_fields = ["display_order", "platform"]

    def get_queryset(self):
        qs = SocialChannel.objects.order_by("display_order", "platform")
        user = self.request.user
        if not (user and user.is_authenticated and user.is_staff):
            qs = qs.filter(is_active=True)
        return qs
