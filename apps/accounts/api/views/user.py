from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework import generics
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema

from apps.accounts.api.serializers import (
    UserProfileSerializer,
    UserStatusSerializer
)


class UserProfileView(generics.RetrieveUpdateAPIView):
    """API view for user profile management"""
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]
    
    @swagger_auto_schema(
        operation_description="Get or update user profile",
        operation_summary="User Profile",
        responses={
            200: openapi.Response(
                description="Profile retrieved/updated successfully",
                schema=UserProfileSerializer,
                examples={
                    "application/json": {
                        "success": True,
                        "data": {
                            "id": "uuid-string",
                            "email": "user@example.com",
                            "username": "username",
                            "first_name": "John",
                            "last_name": "Doe",
                            "country_code": "+1",
                            "phone_number": "1234567890",
                            "country": "United States",
                            "profile_name": "John Doe",
                            "profile_picture": "profile_pictures/photo.jpg",
                            "is_email_verified": True,
                            "is_phone_verified": False,
                            "two_mfa_enabled": False
                        }
                    }
                }
            ),
            400: openapi.Response(
                description="Bad request - validation errors",
                examples={
                    "application/json": {
                        "success": False,
                        "errors": {
                            "phone_number": ["Invalid phone number format."]
                        }
                    }
                }
            ),
            401: openapi.Response(
                description="Unauthorized - authentication required",
                examples={
                    "application/json": {
                        "detail": "Authentication credentials were not provided."
                    }
                }
            )
        },
        tags=["User Management"]
    )
    def get_object(self):
        return self.request.user


@swagger_auto_schema(
    method='get',
    operation_description="Get user verification and account status",
    operation_summary="User Status",
    responses={
        200: openapi.Response(
            description="User status retrieved successfully",
            schema=UserStatusSerializer,
            examples={
                "application/json": {
                    "success": True,
                    "data": {
                        "user_id": "uuid-string",
                        "email": "user@example.com",
                        "username": "username",
                        "is_email_verified": True,
                        "is_phone_verified": False,
                        "is_verified": True,
                        "is_active": True,
                        "country_code": "+1",
                        "phone_number": "1234567890",
                        "full_phone_number": "+11234567890"
                    }
                }
            }
        ),
        401: openapi.Response(
            description="Unauthorized - authentication required",
            examples={
                "application/json": {
                    "detail": "Authentication credentials were not provided."
                }
            }
        )
    },
    tags=["User Management"]
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_status(request):
    """Get user verification status"""
    user = request.user
    return Response({
        'success': True,
        'data': {
            'user_id': user.id,
            'email': user.email,
            'username': user.username,
            'is_email_verified': user.is_email_verified,
            'is_phone_verified': user.is_phone_verified,
            'is_verified': user.is_verified,
            'is_active': user.is_active,
            'country_code': user.country_code,
            'phone_number': user.phone_number,
            'full_phone_number': user.full_phone_number
        }
    })