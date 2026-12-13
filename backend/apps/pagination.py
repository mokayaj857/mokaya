from rest_framework.pagination import PageNumberPagination


class StandardResultsSetPagination(PageNumberPagination):
    """Consistent pagination across public portfolio list endpoints."""

    page_size = 12
    page_size_query_param = "page_size"
    max_page_size = 50
