from django.db.models import Prefetch
from drf_spectacular.utils import OpenApiParameter, OpenApiTypes, extend_schema, extend_schema_view
from rest_framework import viewsets
from rest_framework.filters import OrderingFilter, SearchFilter

from apps.permissions import IsAdminOrReadOnly

from .models import Skill, SkillCategory
from .serializers import SkillCategorySerializer, SkillSerializer


@extend_schema_view(
    list=extend_schema(tags=["Skills"], summary="List skill categories with nested skills"),
    retrieve=extend_schema(tags=["Skills"], summary="Retrieve a skill category by slug"),
    create=extend_schema(tags=["Skills"], summary="Create a skill category (Admin)"),
    update=extend_schema(tags=["Skills"], summary="Update a skill category (Admin)"),
    partial_update=extend_schema(tags=["Skills"], summary="Partially update a skill category (Admin)"),
    destroy=extend_schema(tags=["Skills"], summary="Delete a skill category (Admin)"),
)
class SkillCategoryViewSet(viewsets.ModelViewSet):
    serializer_class = SkillCategorySerializer
    permission_classes = [IsAdminOrReadOnly]
    lookup_field = "slug"
    pagination_class = None
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["name", "badge", "skills__name"]
    ordering_fields = ["display_order", "name"]

    def get_queryset(self):
        return SkillCategory.objects.prefetch_related(
            Prefetch("skills", queryset=Skill.objects.order_by("display_order", "name"))
        ).order_by("display_order", "name")


@extend_schema_view(
    list=extend_schema(
        tags=["Skills"],
        summary="List skills",
        parameters=[
            OpenApiParameter("category", OpenApiTypes.STR, description="Filter by category slug"),
            OpenApiParameter("featured", OpenApiTypes.BOOL, description="Filter featured skills (true/false)"),
        ],
    ),
    retrieve=extend_schema(tags=["Skills"], summary="Retrieve a skill by slug"),
    create=extend_schema(tags=["Skills"], summary="Create a skill (Admin)"),
    update=extend_schema(tags=["Skills"], summary="Update a skill (Admin)"),
    partial_update=extend_schema(tags=["Skills"], summary="Partially update a skill (Admin)"),
    destroy=extend_schema(tags=["Skills"], summary="Delete a skill (Admin)"),
)
class SkillViewSet(viewsets.ModelViewSet):
    serializer_class = SkillSerializer
    permission_classes = [IsAdminOrReadOnly]
    lookup_field = "slug"
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["name", "role", "category__name"]
    ordering_fields = ["display_order", "proficiency", "name"]

    def get_queryset(self):
        qs = Skill.objects.select_related("category").order_by("category__display_order", "display_order", "name")
        category = self.request.query_params.get("category")
        featured = self.request.query_params.get("featured")
        if category:
            qs = qs.filter(category__slug=category)
        if featured is not None:
            if featured.lower() == "true":
                qs = qs.filter(is_featured=True)
            elif featured.lower() == "false":
                qs = qs.filter(is_featured=False)
        return qs
