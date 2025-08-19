import requests
from django.conf import settings
from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import get_user_model, authenticate
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from rest_framework_simplejwt.tokens import RefreshToken
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
import random
import string
import json

from apps.accounts.api.serializers import (
    ForgotPasswordSerializer, ResetPasswordSerializer
)
from utils.country_codes import get_all_country_codes
from ...services import send_phone_verification
from ...models import PasswordReset

User = get_user_model()


class ForgotPasswordView(APIView):
    """API view for forgot password request"""
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="Request password reset for a registered email",
        operation_summary="Forgot Password",
        request_body=ForgotPasswordSerializer,
        responses={
            200: openapi.Response(
                description="Password reset email sent successfully",
                examples={
                    "application/json": {
                        "success": True,
                        "message": "Password reset link has been sent to your email."
                    }
                }
            ),
            400: openapi.Response(
                description="Bad request - validation errors",
                examples={
                    "application/json": {
                        "success": False,
                        "errors": {
                            "email": ["This field is required."]
                        }
                    }
                }
            ),
            404: openapi.Response(
                description="Email not found",
                examples={
                    "application/json": {
                        "success": False,
                        "message": "No user found with this email address."
                    }
                }
            )
        },
        tags=["Authentication"]
    )
    def post(self, request):
        """Send password reset email"""
        serializer = ForgotPasswordSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            
            try:
                user = User.objects.get(email=email)
                
                # Generate unique token
                import secrets
                token = secrets.token_urlsafe(32)
                
                # Create password reset record
                PasswordReset.objects.create(
                    user=user,
                    token=token,
                    expires_at=timezone.now() + timezone.timedelta(hours=24)
                )
                
                # Send password reset email
                reset_link = f"{settings.FRONTEND_URL}/reset-password?token={token}"
                
                try:
                    send_mail(
                        subject='Reset Your Password - Campix AI',
                        message=f'''
                        Hello {user.username or user.email},
                        
                        You requested a password reset for your Campix AI account.
                        
                        Click the following link to reset your password:
                        {reset_link}
                        
                        This link will expire in 24 hours.
                        
                        If you didn't request this password reset, please ignore this email.
                        
                        Best regards,
                        Campix AI Team
                        ''',
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=[user.email],
                        fail_silently=False,
                    )
                    
                    return Response({
                        'success': True,
                        'message': 'Password reset link has been sent to your email.'
                    })
                    
                except Exception as e:
                    # Log the error
                    print(f"Failed to send password reset email: {e}")
                    return Response({
                        'success': False,
                        'message': 'Failed to send password reset email. Please try again later.'
                    }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                    
            except User.DoesNotExist:
                # Don't reveal if email exists or not for security
                return Response({
                    'success': True,
                    'message': 'Password reset link has been sent to your email.'
                })
        
        return Response({
            'success': False,
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


class ResetPasswordView(APIView):
    """API view for password reset"""
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="Reset password using reset token",
        operation_summary="Reset Password",
        request_body=ResetPasswordSerializer,
        responses={
            200: openapi.Response(
                description="Password reset successfully",
                examples={
                    "application/json": {
                        "success": True,
                        "message": "Password has been reset successfully. You can now login with your new password."
                    }
                }
            ),
            400: openapi.Response(
                description="Bad request - validation errors or invalid token",
                examples={
                    "application/json": {
                        "success": False,
                        "message": "Invalid or expired reset token."
                    }
                }
            )
        },
        tags=["Authentication"]
    )
    def post(self, request):
        """Reset password with token"""
        serializer = ResetPasswordSerializer(data=request.data)
        if serializer.is_valid():
            token = serializer.validated_data['token']
            new_password = serializer.validated_data['new_password']
            
            try:
                # Find valid password reset record
                password_reset = PasswordReset.objects.get(
                    token=token,
                    is_used=False,
                    expires_at__gt=timezone.now()
                )
                
                # Update user password
                user = password_reset.user
                user.set_password(new_password)
                user.save()
                
                # Mark token as used
                password_reset.is_used = True
                password_reset.save()
                
                return Response({
                    'success': True,
                    'message': 'Password has been reset successfully. You can now login with your new password.'
                })
                
            except PasswordReset.DoesNotExist:
                return Response({
                    'success': False,
                    'message': 'Invalid or expired reset token.'
                }, status=status.HTTP_400_BAD_REQUEST)
        
        return Response({
            'success': False,
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST) 