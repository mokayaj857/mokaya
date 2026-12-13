from django.db import connections
from django.db.utils import OperationalError
from drf_spectacular.utils import OpenApiResponse, extend_schema, inline_serializer
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthCheckView(APIView):
    """Public service & PostgreSQL connectivity health probe."""

    permission_classes = [AllowAny]
    throttle_classes = []

    @extend_schema(
        tags=["System"],
        summary="Service & database health check",
        description="Verifies Django application health and executes SELECT 1 against the default database.",
        responses={
            200: OpenApiResponse(
                response=inline_serializer(
                    name="HealthOkResponse",
                    fields={
                        "status": serializers.CharField(),
                        "database": serializers.CharField(),
                    },
                ),
                description="Service and database are healthy.",
            ),
            503: OpenApiResponse(
                response=inline_serializer(
                    name="HealthErrorResponse",
                    fields={
                        "status": serializers.CharField(),
                        "database": serializers.CharField(),
                    },
                ),
                description="Database connection unavailable.",
            ),
        },
    )
    def get(self, request):
        try:
            with connections["default"].cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
        except OperationalError:
            return Response(
                {"status": "degraded", "database": "unavailable"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        return Response(
            {"status": "ok", "database": "connected"},
            status=status.HTTP_200_OK,
        )
