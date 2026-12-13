from drf_spectacular.utils import OpenApiParameter, OpenApiTypes, extend_schema, extend_schema_view
from rest_framework import viewsets
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser

from apps.permissions import IsAdminOrReadOnly

from .models import Project, ProjectImage
from .serializers import (
    ProjectDetailSerializer,
    ProjectImageSerializer,
    ProjectListSerializer,
    ProjectWriteSerializer,
)


@extend_schema_view(
    list=extend_schema(
        tags=["Projects"],
        summary="List portfolio projects",
        description="Public visitors receive only published (`live`) projects. Administrators see all statuses.",
        parameters=[
            OpenApiParameter("category", OpenApiTypes.STR, description="Case-insensitive category match"),
            OpenApiParameter("featured", OpenApiTypes.BOOL, description="Filter featured projects (true/false)"),
            OpenApiParameter("ecosystem", OpenApiTypes.STR, description="Case-insensitive ecosystem filter"),
            OpenApiParameter("skill", OpenApiTypes.STR, description="Filter by related skill slug"),
            OpenApiParameter("status", OpenApiTypes.STR, description="Admin filter: live, in_dev, archived"),
        ],
    ),
    retrieve=extend_schema(tags=["Projects"], summary="Retrieve full project detail by slug"),
    create=extend_schema(tags=["Projects"], summary="Create a project (Admin)"),
    update=extend_schema(tags=["Projects"], summary="Update a project (Admin)"),
    partial_update=extend_schema(tags=["Projects"], summary="Partially update a project (Admin)"),
    destroy=extend_schema(tags=["Projects"], summary="Delete a project (Admin)"),
)
class ProjectViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminOrReadOnly]
    lookup_field = "slug"
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["title", "subtitle", "description", "ecosystem", "category", "skills__name"]
    ordering_fields = ["display_order", "number", "created_at"]

    def get_serializer_class(self):
        if self.action in ("create", "update", "partial_update"):
            return ProjectWriteSerializer
        if self.action == "retrieve":
            return ProjectDetailSerializer
        return ProjectListSerializer

    def get_queryset(self):
        qs = (
            Project.objects.prefetch_related("images", "skills", "pillars", "metrics", "invariants")
            .order_by("display_order", "number", "title")
            .distinct()
        )
        user = self.request.user
        is_admin = bool(user and user.is_authenticated and user.is_staff)

        if not is_admin:
            qs = qs.filter(status=Project.StatusChoices.LIVE)
        else:
            status_param = self.request.query_params.get("status")
            if status_param:
                qs = qs.filter(status=status_param)

        category = self.request.query_params.get("category")
        ecosystem = self.request.query_params.get("ecosystem")
        featured = self.request.query_params.get("featured")
        skill_slug = self.request.query_params.get("skill")

        if category:
            qs = qs.filter(category__icontains=category)
        if ecosystem:
            qs = qs.filter(ecosystem__icontains=ecosystem)
        if skill_slug:
            qs = qs.filter(skills__slug=skill_slug)
        if featured is not None:
            if featured.lower() == "true":
                qs = qs.filter(featured=True)
            elif featured.lower() == "false":
                qs = qs.filter(featured=False)

        return qs


@extend_schema_view(
    list=extend_schema(
        tags=["Projects"],
        summary="List project images",
        parameters=[
            OpenApiParameter("project", OpenApiTypes.STR, description="Filter by project slug"),
        ],
    ),
    retrieve=extend_schema(tags=["Projects"], summary="Retrieve project image metadata"),
    create=extend_schema(tags=["Projects"], summary="Upload a project image (Admin)"),
    update=extend_schema(tags=["Projects"], summary="Update project image metadata (Admin)"),
    partial_update=extend_schema(tags=["Projects"], summary="Partially update project image metadata (Admin)"),
    destroy=extend_schema(tags=["Projects"], summary="Delete project image (Admin)"),
)
class ProjectImageViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectImageSerializer
    permission_classes = [IsAdminOrReadOnly]
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    filter_backends = [OrderingFilter]
    ordering_fields = ["display_order", "is_primary", "id"]

    def get_queryset(self):
        qs = ProjectImage.objects.select_related("project").order_by("-is_primary", "display_order", "id")
        user = self.request.user
        if not (user and user.is_authenticated and user.is_staff):
            qs = qs.filter(project__status=Project.StatusChoices.LIVE)
        project_slug = self.request.query_params.get("project")
        if project_slug:
            qs = qs.filter(project__slug=project_slug)
        return qs
