from drf_spectacular.utils import OpenApiParameter, OpenApiTypes, extend_schema, extend_schema_view
from rest_framework import viewsets
from rest_framework.filters import OrderingFilter, SearchFilter

from apps.permissions import IsAdminOrReadOnly

from .models import Certification, Education
from .serializers import CertificationSerializer, EducationSerializer


@extend_schema_view(
    list=extend_schema(
        tags=["Education"],
        summary="List academic education records",
        parameters=[
            OpenApiParameter("is_current", OpenApiTypes.BOOL, description="Filter ongoing education"),
        ],
    ),
    retrieve=extend_schema(tags=["Education"], summary="Retrieve an education record"),
    create=extend_schema(tags=["Education"], summary="Create an education record (Admin)"),
    update=extend_schema(tags=["Education"], summary="Update an education record (Admin)"),
    partial_update=extend_schema(tags=["Education"], summary="Partially update an education record (Admin)"),
    destroy=extend_schema(tags=["Education"], summary="Delete an education record (Admin)"),
)
class EducationViewSet(viewsets.ModelViewSet):
    serializer_class = EducationSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["institution", "degree", "field_of_study", "description"]
    ordering_fields = ["display_order", "start_date"]

    def get_queryset(self):
        qs = Education.objects.order_by("display_order", "-start_date")
        is_current = self.request.query_params.get("is_current")
        if is_current is not None:
            if is_current.lower() == "true":
                qs = qs.filter(is_current=True)
            elif is_current.lower() == "false":
                qs = qs.filter(is_current=False)
        return qs


@extend_schema_view(
    list=extend_schema(tags=["Education"], summary="List verified certifications"),
    retrieve=extend_schema(tags=["Education"], summary="Retrieve a certification"),
    create=extend_schema(tags=["Education"], summary="Create a certification (Admin)"),
    update=extend_schema(tags=["Education"], summary="Update a certification (Admin)"),
    partial_update=extend_schema(tags=["Education"], summary="Partially update a certification (Admin)"),
    destroy=extend_schema(tags=["Education"], summary="Delete a certification (Admin)"),
)
class CertificationViewSet(viewsets.ModelViewSet):
    serializer_class = CertificationSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["title", "issuer", "credential_id"]
    ordering_fields = ["display_order", "issue_date"]

    def get_queryset(self):
        return Certification.objects.prefetch_related("related_skills").order_by("display_order", "-issue_date")
