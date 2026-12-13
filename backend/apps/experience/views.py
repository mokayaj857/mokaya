from drf_spectacular.utils import OpenApiParameter, OpenApiTypes, extend_schema, extend_schema_view
from rest_framework import viewsets
from rest_framework.filters import OrderingFilter, SearchFilter

from apps.permissions import IsAdminOrReadOnly

from .models import Experience, Milestone
from .serializers import ExperienceSerializer, MilestoneSerializer


@extend_schema_view(
    list=extend_schema(
        tags=["Experience & Milestones"],
        summary="List engineering experience roles",
        parameters=[
            OpenApiParameter("is_current", OpenApiTypes.BOOL, description="Filter active roles (true/false)"),
            OpenApiParameter("employment_type", OpenApiTypes.STR, description="Filter by employment type"),
        ],
    ),
    retrieve=extend_schema(tags=["Experience & Milestones"], summary="Retrieve an experience entry"),
    create=extend_schema(tags=["Experience & Milestones"], summary="Create an experience entry (Admin)"),
    update=extend_schema(tags=["Experience & Milestones"], summary="Update an experience entry (Admin)"),
    partial_update=extend_schema(tags=["Experience & Milestones"], summary="Partially update an experience entry (Admin)"),
    destroy=extend_schema(tags=["Experience & Milestones"], summary="Delete an experience entry (Admin)"),
)
class ExperienceViewSet(viewsets.ModelViewSet):
    serializer_class = ExperienceSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["role", "organization", "summary", "location"]
    ordering_fields = ["display_order", "start_date"]

    def get_queryset(self):
        qs = Experience.objects.prefetch_related("skills").order_by("display_order", "-start_date")
        is_current = self.request.query_params.get("is_current")
        employment_type = self.request.query_params.get("employment_type")
        if is_current is not None:
            if is_current.lower() == "true":
                qs = qs.filter(is_current=True)
            elif is_current.lower() == "false":
                qs = qs.filter(is_current=False)
        if employment_type:
            qs = qs.filter(employment_type=employment_type)
        return qs


@extend_schema_view(
    list=extend_schema(
        tags=["Experience & Milestones"],
        summary="List milestones and hackathon distinctions",
        parameters=[
            OpenApiParameter("domain", OpenApiTypes.STR, description="Filter domain: connectivity, ai, blockchain, systems"),
            OpenApiParameter("featured", OpenApiTypes.BOOL, description="Filter featured distinctions"),
            OpenApiParameter("rank_tier", OpenApiTypes.STR, description="Filter tier: gold, silver, accent"),
        ],
    ),
    retrieve=extend_schema(tags=["Experience & Milestones"], summary="Retrieve a milestone by slug"),
    create=extend_schema(tags=["Experience & Milestones"], summary="Create a milestone (Admin)"),
    update=extend_schema(tags=["Experience & Milestones"], summary="Update a milestone (Admin)"),
    partial_update=extend_schema(tags=["Experience & Milestones"], summary="Partially update a milestone (Admin)"),
    destroy=extend_schema(tags=["Experience & Milestones"], summary="Delete a milestone (Admin)"),
)
class MilestoneViewSet(viewsets.ModelViewSet):
    serializer_class = MilestoneSerializer
    permission_classes = [IsAdminOrReadOnly]
    lookup_field = "slug"
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["title", "project_name", "organization", "description", "badge"]
    ordering_fields = ["display_order", "awarded_date"]

    def get_queryset(self):
        qs = Milestone.objects.select_related("related_project").prefetch_related("links").order_by(
            "display_order", "-awarded_date", "id"
        )
        domain = self.request.query_params.get("domain")
        featured = self.request.query_params.get("featured")
        rank_tier = self.request.query_params.get("rank_tier")
        if domain:
            qs = qs.filter(domain=domain)
        if rank_tier:
            qs = qs.filter(rank_tier=rank_tier)
        if featured is not None:
            if featured.lower() == "true":
                qs = qs.filter(featured=True)
            elif featured.lower() == "false":
                qs = qs.filter(featured=False)
        return qs
