"""
Examples of how to use the APIResponse and ResponseMixin classes.

This file demonstrates various response patterns that can be used
across your Django REST Framework API views.
"""

from .responses import APIResponse, ResponseMixin
from rest_framework import status


# Example 1: Using APIResponse directly in views
def example_direct_usage():
    """Example of using APIResponse directly in view functions."""
    
    # Success response
    success_response = APIResponse.success(
        data={"user_id": 123, "username": "john_doe"},
        message="User retrieved successfully"
    )
    
    # Error response
    error_response = APIResponse.error(
        message="User not found",
        status_code=status.HTTP_404_NOT_FOUND,
        error_code="USER_NOT_FOUND"
    )
    
    # Validation error response
    validation_response = APIResponse.validation_error(
        errors={
            "email": ["This field is required."],
            "password": ["Password must be at least 8 characters."]
        },
        message="Please correct the validation errors"
    )
    
    # Paginated response
    paginated_response = APIResponse.paginated(
        data=[{"id": 1}, {"id": 2}, {"id": 3}],
        count=100,
        page=1,
        page_size=10,
        message="Users retrieved successfully"
    )
    
    return {
        "success": success_response,
        "error": error_response,
        "validation": validation_response,
        "paginated": paginated_response
    }


# Example 2: Using ResponseMixin in ViewSets
class ExampleViewSet(ResponseMixin):
    """Example ViewSet showing ResponseMixin usage."""
    
    def list(self, request):
        """Example list method with standardized response."""
        try:
            # Your business logic here
            data = [{"id": 1}, {"id": 2}]
            return self.success_response(
                data=data,
                message="Items retrieved successfully"
            )
        except Exception as e:
            return self.error_response(
                message="Failed to retrieve items",
                error_code="LIST_FAILED"
            )
    
    def create(self, request):
        """Example create method with standardized response."""
        # Your validation logic here
        if not request.data:
            return self.validation_error_response(
                errors={"detail": "Request data is required"},
                message="No data provided"
            )
        
        # Your creation logic here
        created_item = {"id": 123, "name": "New Item"}
        return self.created(
            data=created_item,
            message="Item created successfully"
        )
    
    def update(self, request, pk=None):
        """Example update method with standardized response."""
        # Your update logic here
        updated_item = {"id": pk, "name": "Updated Item"}
        return self.updated(
            data=updated_item,
            message="Item updated successfully"
        )
    
    def destroy(self, request, pk=None):
        """Example destroy method with standardized response."""
        # Your deletion logic here
        return self.deleted(message="Item deleted successfully")


# Example 3: Common response patterns
class CommonResponsePatterns:
    """Examples of common response patterns you might use."""
    
    @staticmethod
    def not_found_response():
        """Standard 404 response."""
        return APIResponse.not_found(
            message="The requested resource was not found",
            error_code="RESOURCE_NOT_FOUND"
        )
    
    @staticmethod
    def unauthorized_response():
        """Standard 401 response."""
        return APIResponse.unauthorized(
            message="Authentication credentials were not provided",
            error_code="AUTHENTICATION_REQUIRED"
        )
    
    @staticmethod
    def forbidden_response():
        """Standard 403 response."""
        return APIResponse.forbidden(
            message="You do not have permission to perform this action",
            error_code="INSUFFICIENT_PERMISSIONS"
        )
    
    @staticmethod
    def server_error_response():
        """Standard 500 response."""
        return APIResponse.server_error(
            message="An unexpected error occurred",
            error_code="INTERNAL_SERVER_ERROR"
        )
    
    @staticmethod
    def created_with_meta():
        """Created response with additional metadata."""
        return APIResponse.created(
            data={"id": 123, "name": "New Resource"},
            message="Resource created successfully"
        )
    
    @staticmethod
    def success_with_meta():
        """Success response with metadata."""
        return APIResponse.success(
            data={"items": [1, 2, 3]},
            message="Data retrieved successfully",
            meta={
                "total_count": 3,
                "filtered_by": "status=active",
                "cache_info": {
                    "cached": True,
                    "ttl": 300
                }
            }
        )


# Example 4: Custom response patterns for specific use cases
class CustomResponsePatterns:
    """Custom response patterns for specific business logic."""
    
    @staticmethod
    def sync_in_progress():
        """Response for sync operations that are in progress."""
        return APIResponse.success(
            data={"sync_id": "sync_123", "status": "in_progress"},
            message="Sync operation started successfully",
            meta={
                "estimated_completion": "2024-01-15T10:30:00Z",
                "progress": 0
            }
        )
    
    @staticmethod
    def partial_success():
        """Response for operations that partially succeeded."""
        return APIResponse.success(
            data={
                "successful_items": [1, 2, 3],
                "failed_items": [4, 5],
                "errors": {
                    "item_4": "Validation failed",
                    "item_5": "Permission denied"
                }
            },
            message="Operation completed with some failures",
            meta={
                "total_processed": 5,
                "success_count": 3,
                "failure_count": 2
            }
        )
    
    @staticmethod
    def rate_limited():
        """Response for rate-limited requests."""
        return APIResponse.error(
            message="Rate limit exceeded",
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            error_code="RATE_LIMIT_EXCEEDED",
            errors={
                "retry_after": 60,
                "limit": "100 requests per hour",
                "reset_time": "2024-01-15T11:00:00Z"
            }
        )


if __name__ == "__main__":
    # This file is meant to be imported, not run directly
    print("This file contains examples of the response classes.")
    print("Import and use these classes in your Django views.") 