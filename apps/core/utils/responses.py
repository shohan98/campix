from rest_framework.response import Response
from rest_framework import status
from typing import Any, Dict, List, Optional, Union
import logging

logger = logging.getLogger(__name__)


class APIResponse:
    """
    Common response class for standardized API responses across the application.
    
    This class provides consistent response patterns for:
    - Success responses with data
    - Error responses with appropriate status codes
    - Paginated responses
    - Validation error responses
    """
    
    @staticmethod
    def success(
        data: Any = None,
        message: str = "Success",
        status_code: int = status.HTTP_200_OK,
        meta: Optional[Dict[str, Any]] = None
    ) -> Response:
        """
        Create a successful response.
        
        Args:
            data: The response data
            message: Success message
            status_code: HTTP status code (default: 200)
            meta: Additional metadata for the response
            
        Returns:
            Response object with standardized success format
        """
        response_data = {
            "status": "success",
            "message": message,
            "data": data
        }
        
        if meta:
            response_data["meta"] = meta
            
        return Response(response_data, status=status_code)
    
    @staticmethod
    def error(
        message: str = "An error occurred",
        status_code: int = status.HTTP_400_BAD_REQUEST,
        errors: Optional[Union[List[str], Dict[str, Any]]] = None,
        error_code: Optional[str] = None
    ) -> Response:
        """
        Create an error response.
        
        Args:
            message: Error message
            status_code: HTTP status code (default: 400)
            errors: List of errors or error details
            error_code: Custom error code for client handling
            
        Returns:
            Response object with standardized error format
        """
        response_data = {
            "status": "error",
            "message": message,
            "error_code": error_code
        }
        
        if errors:
            response_data["errors"] = errors
            
        return Response(response_data, status=status_code)
    
    @staticmethod
    def validation_error(
        errors: Union[List[str], Dict[str, Any]],
        message: str = "Validation failed"
    ) -> Response:
        """
        Create a validation error response.
        
        Args:
            errors: Validation errors
            message: Error message
            
        Returns:
            Response object with validation error format
        """
        return APIResponse.error(
            message=message,
            status_code=status.HTTP_400_BAD_REQUEST,
            errors=errors,
            error_code="VALIDATION_ERROR"
        )
    
    @staticmethod
    def not_found(
        message: str = "Resource not found",
        error_code: str = "NOT_FOUND"
    ) -> Response:
        """
        Create a not found response.
        
        Args:
            message: Error message
            error_code: Custom error code
            
        Returns:
            Response object with 404 status
        """
        return APIResponse.error(
            message=message,
            status_code=status.HTTP_404_NOT_FOUND,
            error_code=error_code
        )
    
    @staticmethod
    def unauthorized(
        message: str = "Authentication required",
        error_code: str = "UNAUTHORIZED"
    ) -> Response:
        """
        Create an unauthorized response.
        
        Args:
            message: Error message
            error_code: Custom error code
            
        Returns:
            Response object with 401 status
        """
        return APIResponse.error(
            message=message,
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code=error_code
        )
    
    @staticmethod
    def forbidden(
        message: str = "Access denied",
        error_code: str = "FORBIDDEN"
    ) -> Response:
        """
        Create a forbidden response.
        
        Args:
            message: Error message
            error_code: Custom error code
            
        Returns:
            Response object with 403 status
        """
        return APIResponse.error(
            message=message,
            status_code=status.HTTP_403_FORBIDDEN,
            error_code=error_code
        )
    
    @staticmethod
    def server_error(
        message: str = "Internal server error",
        error_code: str = "SERVER_ERROR"
    ) -> Response:
        """
        Create a server error response.
        
        Args:
            message: Error message
            error_code: Custom error code
            
        Returns:
            Response object with 500 status
        """
        return APIResponse.error(
            message=message,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            error_code=error_code
        )
    
    @staticmethod
    def paginated(
        data: List[Any],
        count: int,
        page: int,
        page_size: int,
        message: str = "Data retrieved successfully",
        meta: Optional[Dict[str, Any]] = None
    ) -> Response:
        """
        Create a paginated response.
        
        Args:
            data: List of items for current page
            count: Total number of items
            page: Current page number
            page_size: Number of items per page
            message: Success message
            meta: Additional metadata
            
        Returns:
            Response object with pagination metadata
        """
        total_pages = (count + page_size - 1) // page_size
        
        pagination_meta = {
            "pagination": {
                "count": count,
                "page": page,
                "page_size": page_size,
                "total_pages": total_pages,
                "has_next": page < total_pages,
                "has_previous": page > 1
            }
        }
        
        if meta:
            pagination_meta.update(meta)
        
        return APIResponse.success(
            data=data,
            message=message,
            meta=pagination_meta
        )
    
    @staticmethod
    def created(
        data: Any = None,
        message: str = "Resource created successfully"
    ) -> Response:
        """
        Create a created response (201).
        
        Args:
            data: The created resource data
            message: Success message
            
        Returns:
            Response object with 201 status
        """
        return APIResponse.success(
            data=data,
            message=message,
            status_code=status.HTTP_201_CREATED
        )
    
    @staticmethod
    def updated(
        data: Any = None,
        message: str = "Resource updated successfully"
    ) -> Response:
        """
        Create an updated response.
        
        Args:
            data: The updated resource data
            message: Success message
            
        Returns:
            Response object with 200 status
        """
        return APIResponse.success(
            data=data,
            message=message,
            status_code=status.HTTP_200_OK
        )
    
    @staticmethod
    def deleted(
        message: str = "Resource deleted successfully"
    ) -> Response:
        """
        Create a deleted response.
        
        Args:
            message: Success message
            
        Returns:
            Response object with 200 status
        """
        return APIResponse.success(
            data=None,
            message=message,
            status_code=status.HTTP_200_OK
        )


class ResponseMixin:
    """
    Mixin class that can be used in ViewSets to provide standardized response methods.
    """
    
    def success_response(
        self,
        data: Any = None,
        message: str = "Success",
        status_code: int = status.HTTP_200_OK,
        meta: Optional[Dict[str, Any]] = None
    ) -> Response:
        """Helper method for success responses in ViewSets."""
        return APIResponse.success(data, message, status_code, meta)
    
    def error_response(
        self,
        message: str = "An error occurred",
        status_code: int = status.HTTP_400_BAD_REQUEST,
        errors: Optional[Union[List[str], Dict[str, Any]]] = None,
        error_code: Optional[str] = None
    ) -> Response:
        """Helper method for error responses in ViewSets."""
        return APIResponse.error(message, status_code, errors, error_code)
    
    def validation_error_response(
        self,
        errors: Union[List[str], Dict[str, Any]],
        message: str = "Validation failed"
    ) -> Response:
        """Helper method for validation error responses in ViewSets."""
        return APIResponse.validation_error(errors, message) 