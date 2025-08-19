from rest_framework import status
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django_filters import rest_framework as filters


class CustomPagination(PageNumberPagination):
    """
    Custom pagination class
    """
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


class FilterMixin:
    """
    Mixin to add filtering capabilities to viewsets
    """
    filter_backends = (filters.DjangoFilterBackend,)
    filterset_fields = []
    search_fields = []
    ordering_fields = []


class ResponseMixin:
    """
    Mixin to standardize API responses
    """
    def success_response(self, data=None, message="Success", status_code=status.HTTP_200_OK):
        response_data = {
            'success': True,
            'message': message,
            'data': data
        }
        return Response(response_data, status=status_code)
    
    def error_response(self, message="Error occurred", errors=None, status_code=status.HTTP_400_BAD_REQUEST):
        response_data = {
            'success': False,
            'message': message,
            'errors': errors
        }
        return Response(response_data, status=status_code)


class PermissionMixin:
    """
    Mixin to handle custom permissions
    """
    def has_object_permission(self, request, view, obj):
        # Check if user owns the object
        if hasattr(obj, 'user'):
            return obj.user == request.user
        return True


class AuditMixin:
    """
    Mixin to automatically track creation and modification times
    """
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
    
    def perform_update(self, serializer):
        serializer.save(updated_by=self.request.user) 