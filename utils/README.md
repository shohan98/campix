# Standardized API Response System

This module provides a consistent and standardized way to handle API responses across your Django REST Framework application.

## Overview

The response system consists of two main classes:
- **`APIResponse`**: Static methods for creating standardized responses
- **`ResponseMixin`**: Mixin class for ViewSets to provide helper methods

## Features

- ✅ Consistent response format across all endpoints
- ✅ Standardized success and error responses
- ✅ Built-in pagination support
- ✅ Custom error codes for client-side handling
- ✅ Metadata support for additional information
- ✅ Easy integration with existing ViewSets

## Response Format

All responses follow this consistent structure:

### Success Response
```json
{
  "status": "success",
  "message": "Operation completed successfully",
  "data": {...},
  "meta": {...}  // Optional
}
```

### Error Response
```json
{
  "status": "error",
  "message": "Error description",
  "error_code": "CUSTOM_ERROR_CODE",
  "errors": {...}  // Optional
}
```

## Quick Start

### 1. Import the Response Classes

```python
from utils import APIResponse, ResponseMixin
```

### 2. Use in View Functions

```python
from utils import APIResponse

def my_view(request):
    try:
        # Your business logic
        data = {"id": 123, "name": "Example"}
        return APIResponse.success(
            data=data,
            message="Data retrieved successfully"
        )
    except Exception as e:
        return APIResponse.error(
            message="Failed to retrieve data",
            error_code="RETRIEVAL_FAILED"
        )
```

### 3. Use in ViewSets

```python
from utils import ResponseMixin

class MyViewSet(viewsets.ModelViewSet, ResponseMixin):
    
    def list(self, request):
        try:
            data = self.get_queryset()
            serializer = self.get_serializer(data, many=True)
            return self.success_response(
                data=serializer.data,
                message="Items retrieved successfully"
            )
        except Exception as e:
            return self.error_response(
                message="Failed to retrieve items",
                error_code="LIST_FAILED"
            )
    
    def create(self, request):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return self.created(
                data=serializer.data,
                message="Item created successfully"
            )
        return self.validation_error_response(serializer.errors)
```

## Available Response Methods

### APIResponse Static Methods

#### Success Responses
- `APIResponse.success(data, message, status_code, meta)` - General success response
- `APIResponse.created(data, message)` - 201 Created response
- `APIResponse.updated(data, message)` - 200 OK for updates
- `APIResponse.deleted(message)` - 200 OK for deletions

#### Error Responses
- `APIResponse.error(message, status_code, errors, error_code)` - General error response
- `APIResponse.validation_error(errors, message)` - 400 Validation error
- `APIResponse.not_found(message, error_code)` - 404 Not found
- `APIResponse.unauthorized(message, error_code)` - 401 Unauthorized
- `APIResponse.forbidden(message, error_code)` - 403 Forbidden
- `APIResponse.server_error(message, error_code)` - 500 Server error

#### Special Responses
- `APIResponse.paginated(data, count, page, page_size, message, meta)` - Paginated data response

### ResponseMixin Methods

- `self.success_response(data, message, status_code, meta)` - Success response helper
- `self.error_response(message, status_code, errors, error_code)` - Error response helper
- `self.validation_error_response(errors, message)` - Validation error helper

## Examples

### Basic Success Response
```python
return APIResponse.success(
    data={"user": user_data},
    message="User retrieved successfully"
)
```

### Error with Custom Code
```python
return APIResponse.error(
    message="Rate limit exceeded",
    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
    error_code="RATE_LIMIT_EXCEEDED"
)
```

### Validation Error
```python
return APIResponse.validation_error(
    errors=serializer.errors,
    message="Please correct the validation errors"
)
```

### Paginated Response
```python
return APIResponse.paginated(
    data=serializer.data,
    count=total_count,
    page=page_number,
    page_size=page_size,
    message="Users retrieved successfully"
)
```

### Response with Metadata
```python
return APIResponse.success(
    data=serializer.data,
    message="Data retrieved successfully",
    meta={
        "cache_info": {"cached": True, "ttl": 300},
        "filter_applied": "status=active"
    }
)
```

## Error Codes

Use consistent error codes across your application for better client-side handling:

- `VALIDATION_ERROR` - Form/input validation failed
- `NOT_FOUND` - Resource not found
- `UNAUTHORIZED` - Authentication required
- `FORBIDDEN` - Insufficient permissions
- `CONNECTION_FAILED` - External service connection failed
- `SYNC_FAILED` - Data synchronization failed
- `RATE_LIMIT_EXCEEDED` - Too many requests
- `SERVER_ERROR` - Internal server error

## Best Practices

1. **Always use consistent error codes** - This helps with client-side error handling
2. **Provide meaningful messages** - Users should understand what went wrong
3. **Include relevant metadata** - Add pagination, cache info, or other useful data
4. **Use appropriate HTTP status codes** - Follow REST conventions
5. **Handle validation errors consistently** - Always use `validation_error_response` for serializer errors

## Migration from Existing Code

### Before (Old Response Format)
```python
return Response({
    'status': 'success',
    'message': 'Success',
    'data': serializer.data
})
```

### After (New Response Format)
```python
return self.success_response(
    data=serializer.data,
    message="Success"
)
```

### Before (Old Error Format)
```python
return Response({
    'status': 'error',
    'message': 'Error message'
}, status=status.HTTP_400_BAD_REQUEST)
```

### After (New Error Format)
```python
return self.error_response(
    message="Error message",
    status_code=status.HTTP_400_BAD_REQUEST
)
```

## Testing

The response classes work seamlessly with Django REST Framework's testing utilities. You can test the response structure in your test cases:

```python
def test_success_response(self):
    response = self.client.get('/api/endpoint/')
    self.assertEqual(response.status_code, 200)
    self.assertEqual(response.data['status'], 'success')
    self.assertIn('data', response.data)
    self.assertIn('message', response.data)
```

## Contributing

When adding new response types:
1. Follow the existing naming conventions
2. Add comprehensive docstrings
3. Include example usage in the examples file
4. Update this README with new functionality 