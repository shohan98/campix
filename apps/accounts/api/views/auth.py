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
    UserRegistrationSerializer, UserProfileSerializer,
    EmailVerificationSerializer, PhoneVerificationSerializer,
    ResendVerificationSerializer, CountryCodeSerializer,
    EmailLoginSerializer, GoogleLoginSerializer, FacebookLoginSerializer,
    UserStatusSerializer, UserStatusDataSerializer,
    ForgotPasswordSerializer, ResetPasswordSerializer,
    UserSessionListSerializer, UserSessionSerializer,
    LogoutSessionSerializer, LogoutAllSessionsSerializer,
    ChangePasswordSerializer
)
from utils.country_codes import get_all_country_codes
from ...services import send_phone_verification
from ...models import PasswordReset

User = get_user_model()


class CountryCodesView(APIView):
    """API view to get list of all country codes"""
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="Get all available country codes for phone number registration",
        operation_summary="Get Country Codes",
        responses={
            200: openapi.Response(
                description="Successfully retrieved country codes",
                schema=CountryCodeSerializer,
                examples={
                    "application/json": {
                        "success": True,
                        "data": [
                            {
                                "name": "United States",
                                "iso": "US",
                                "code": "+1"
                            }
                        ],
                        "count": 1
                    }
                }
            )
        },
        tags=["Country Codes"]
    )
    def get(self, request):
        """Get all country codes"""
        country_codes = get_all_country_codes()
        serializer = CountryCodeSerializer(country_codes, many=True)
        return Response({
            'success': True,
            'data': serializer.data,
            'count': len(country_codes)
        })


class UserRegistrationView(APIView):
    """API view for user registration with email or phone verification"""
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="Register a new user with email or phone verification",
        operation_summary="User Registration",
        request_body=UserRegistrationSerializer,
        responses={
            201: openapi.Response(
                description="User registered successfully",
                examples={
                    "application/json": {
                        "success": True,
                        "message": "User registered successfully. Please check your email for verification.",
                        "data": {
                            "user_id": "uuid-string",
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
                            "email": ["This field is required."],
                            "password": ["This field is required."]
                        }
                    }
                }
            ),
            },
        tags=["Authentication"]
    )
    def post(self, request):
        """Register new user"""
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            
            return Response({
                    'success': True,
                    'message': 'User registered successfully.',
                    'data': {
                        'user_id': user.id,
                    }
                }, status=status.HTTP_201_CREATED)
        return Response({
            'success': False,
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


class EmailVerificationView(APIView):
    """API view for email verification"""
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="Verify user email with verification code",
        operation_summary="Email Verification",
        request_body=EmailVerificationSerializer,
        responses={
            200: openapi.Response(
                description="Email verified successfully and JWT tokens provided",
                examples={
                    "application/json": {
                        "success": True,
                        "message": "Email verified successfully. Your account is now active.",
                        "data": {
                            "user_id": "uuid-string",
                            "email": "user@example.com",
                            "username": "username",
                            "tokens": {
                                "access": "jwt-access-token",
                                "refresh": "jwt-refresh-token"
                            }
                        }
                    }
                }
            ),
            400: openapi.Response(
                description="Bad request - invalid or expired code",
                examples={
                    "application/json": {
                        "success": False,
                        "message": "Invalid or expired verification code."
                    }
                }
            )
        },
        tags=["Verification"]
    )
    def post(self, request):
        """Verify email with code"""
        serializer = EmailVerificationSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            code = serializer.validated_data['code']
            
            try:
                # Find the verification record
                from ...models import EmailVerification
                verification = EmailVerification.objects.get(
                    email=email,
                    code=code,
                    is_used=False,
                    expires_at__gt=timezone.now()
                )
                
                # Mark as used
                verification.is_used = True
                verification.save()
                
                # Activate user
                user = verification.user
                user.is_email_verified = True
                user.is_active = True
                user.save()
                
                # Generate JWT tokens for completed auth flow
                refresh = RefreshToken.for_user(user)
                
                # Create session record
                try:
                    from ...services import create_user_session
                    create_user_session(
                        user=user,
                        request=request,
                        refresh_token=str(refresh),
                        login_method='email_verification'
                    )
                except Exception as e:
                    # Log the error but don't fail the verification
                    print(f"Failed to create session record: {e}")
                
                return Response({
                    'success': True,
                    'message': 'Email verified successfully. Your account is now active.',
                    'data': {
                        'user_id': user.id,
                        'email': user.email,
                        'username': user.username,
                        'tokens': {
                            'access': str(refresh.access_token),
                            'refresh': str(refresh)
                        }
                    }
                })
                
            except EmailVerification.DoesNotExist:
                return Response({
                    'success': False,
                    'message': 'Invalid or expired verification code.'
                }, status=status.HTTP_400_BAD_REQUEST)
        
        return Response({
            'success': False,
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


class PhoneVerificationView(APIView):
    """API view for phone verification"""
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="Verify user phone number with verification code",
        operation_summary="Phone Verification",
        request_body=PhoneVerificationSerializer,
        responses={
            200: openapi.Response(
                description="Phone verified successfully and JWT tokens provided",
                examples={
                    "application/json": {
                        "success": True,
                        "message": "Phone verified successfully. Your account is now active.",
                        "data": {
                            "user_id": "uuid-string",
                            "email": "user@example.com",
                            "username": "username",
                            "tokens": {
                                "access": "jwt-access-token",
                                "refresh": "jwt-refresh-token"
                            }
                        }
                    }
                }
            ),
            400: openapi.Response(
                description="Bad request - invalid or expired code",
                examples={
                    "application/json": {
                        "success": False,
                        "message": "Invalid or expired verification code."
                    }
                }
            )
        },
        tags=["Verification"]
    )
    def post(self, request):
        """Verify phone with code"""
        serializer = PhoneVerificationSerializer(data=request.data)
        if serializer.is_valid():
            country_code = serializer.validated_data['country_code']
            phone_number = serializer.validated_data['phone_number']
            code = serializer.validated_data['code']
            
            from ...services import verify_phone_code
            user = verify_phone_code(country_code, phone_number, code)
            
            if user:
                # Generate JWT tokens for completed auth flow
                refresh = RefreshToken.for_user(user)
                
                # Create session record
                try:
                    from ...services import create_user_session
                    create_user_session(
                        user=user,
                        request=request,
                        refresh_token=str(refresh),
                        login_method='phone_verification'
                    )
                except Exception as e:
                    # Log the error but don't fail the verification
                    print(f"Failed to create session record: {e}")
                
                return Response({
                    'success': True,
                    'message': 'Phone verified successfully. Your account is now active.',
                    'data': {
                        'user_id': user.id,
                        'email': user.email,
                        'username': user.username,
                        'tokens': {
                            'access': str(refresh.access_token),
                            'refresh': str(refresh)
                        }
                    }
                })
            else:
                return Response({
                    'success': False,
                    'message': 'Invalid or expired verification code.'
                }, status=status.HTTP_400_BAD_REQUEST)
        
        return Response({
            'success': False,
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


class EmailLoginView(APIView):
    """API view for email login"""
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="Login with email and password (only for verified users)",
        operation_summary="Email Login",
        request_body=EmailLoginSerializer,
        responses={
            200: openapi.Response(
                description="Login successful",
                examples={
                    "application/json": {
                        "success": True,
                        "message": "Login successful.",
                        "data": {
                            "user_id": "uuid-string",
                            "email": "user@example.com",
                            "username": "username",
                            "is_email_verified": True,
                            "is_phone_verified": False,
                            "tokens": {
                                "access": "jwt-access-token",
                                "refresh": "jwt-refresh-token"
                            }
                        },
                        'need_verification': False
                    }
                }
            ),
            400: openapi.Response(
                description="Bad request - validation errors",
                examples={
                    "application/json": {
                        "success": False,
                        "errors": {
                            "email": ["This field is required."],
                            "password": ["This field is required."]
                        },
                        'need_verification': None
                    }
                }
            ),
            401: openapi.Response(
                description="Unauthorized - invalid credentials",
                examples={
                    "application/json": {
                        "success": False,
                        "message": "Invalid email or password.",
                        'need_verification': None
                    }
                }
            ),
            403: openapi.Response(
                description="Forbidden - user not verified",
                examples={
                    "application/json": {
                        "success": False,
                        "message": "Please verify your email or phone number before logging in.",
                        'need_verification': True
                    }
                }
            )
        },
        tags=["Authentication"]
    )
    def post(self, request):
        """Login with email and password"""
        serializer = EmailLoginSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            password = serializer.validated_data['password']
            
            # Authenticate user
            user = authenticate(request, email=email, password=password)
            
            if user is None:
                return Response({
                    'success': False,
                    'message': 'Invalid email or password.',
                    'need_verification': None
                }, status=status.HTTP_401_UNAUTHORIZED)
            
            # Check if user is verified
            if not user.is_verified or user.two_mfa_enabled:
                return Response({
                    'success': False,
                    'message': 'Please verify your email or phone number before logging in.',
                    'need_verification': True
                }, status=status.HTTP_403_FORBIDDEN)
            
            # Generate JWT tokens
            refresh = RefreshToken.for_user(user)
            
            # Create session record
            try:
                from ...services import create_user_session
                create_user_session(
                    user=user,
                    request=request,
                    refresh_token=str(refresh),
                    login_method='email'
                )
            except Exception as e:
                # Log the error but don't fail the login
                print(f"Failed to create session record: {e}")
            
            return Response({
                'success': True,
                'message': 'Login successful.',
                'need_verification': False,
                'data': {
                    'user_id': user.id,
                    'email': user.email,
                    'username': user.username,
                    'is_email_verified': user.is_email_verified,
                    'is_phone_verified': user.is_phone_verified,
                    'tokens': {
                        'access': str(refresh.access_token),
                        'refresh': str(refresh)
                    }
                }
            })
        
        return Response({
            'success': False,
            'errors': serializer.errors,
            'need_verification': None
        }, status=status.HTTP_400_BAD_REQUEST)


class ResendVerificationView(APIView):
    """API view for resending verification codes"""
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="Resend verification code via email or SMS using user ID and verification type",
        operation_summary="Resend Verification Code", 
        request_body=ResendVerificationSerializer,
        responses={
            200: openapi.Response(
                description="Verification code sent successfully",
                examples={
                    "application/json": {
                        "success": True,
                        "message": "Verification code sent successfully."
                    }
                }
            ),
            400: openapi.Response(
                description="Bad request - validation errors or already verified",
                examples={
                    "application/json": {
                        "success": False,
                        "message": "Email is already verified."
                    }
                }
            ),
            404: openapi.Response(
                description="User not found",
                examples={
                    "application/json": {
                        "success": False,
                        "message": "User not found."
                    }
                }
            ),
            500: openapi.Response(
                description="Internal server error",
                examples={
                    "application/json": {
                        "success": False,
                        "message": "Failed to send verification code."
                    }
                }
            )
        },
        tags=["Verification"]
    )
    def post(self, request):
        """Resend verification code"""
        serializer = ResendVerificationSerializer(data=request.data)
        if serializer.is_valid():
            user_id = serializer.validated_data.get('user_id')
            verification_type = serializer.validated_data.get('verification_type')
            
            try:
                user = User.objects.get(id=user_id)
                
                if verification_type == 'email':                    
                    # Generate new verification code
                    verification_code = ''.join(random.choices(string.digits, k=6))
                    
                    # Update or create verification record
                    from ...models import EmailVerification
                    verification, created = EmailVerification.objects.get_or_create(
                        user=user,
                        email=user.email,
                        defaults={
                            'code': verification_code,
                            'expires_at': timezone.now() + timezone.timedelta(hours=24)
                        }
                    )
                    
                    if not created:
                        verification.code = verification_code
                        verification.expires_at = timezone.now() + timezone.timedelta(hours=24)
                        verification.is_used = False
                        verification.save()
                    
                    # Send verification email
                    try:
                        send_mail(
                            subject='Verify Your Email - Campix AI',
                            message=f'''
                            Your new verification code is: {verification_code}
                            
                            This code will expire in 24 hours.
                            
                            If you didn't request this code, please ignore this email.
                            ''',
                            from_email=settings.DEFAULT_FROM_EMAIL,
                            recipient_list=[user.email],
                            fail_silently=False,
                        )
                        
                        return Response({
                            'success': True,
                            'message': 'Verification code sent successfully.'
                        })
                        
                    except Exception as e:
                        print(f"Failed to send verification email: {e}")
                        return Response({
                            'success': False,
                            'message': 'Failed to send verification email.'
                        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                
                elif verification_type == 'phone':
                    # Send new phone verification code
                    try:
                        send_phone_verification(user, user.country_code, user.phone_number)
                        return Response({
                            'success': True,
                            'message': 'Verification code sent successfully.'
                        })
                    except Exception as e:
                        return Response({
                            'success': False,
                            'message': 'Failed to send verification code.'
                        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                        
            except User.DoesNotExist:
                return Response({
                    'success': False,
                    'message': 'User not found.'
                }, status=status.HTTP_404_NOT_FOUND)
        
        return Response({
            'success': False,
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

class UserSessionsView(APIView):
    """API view for managing user sessions"""
    permission_classes = [IsAuthenticated]
    
    @swagger_auto_schema(
        operation_description="Get all active sessions for the authenticated user",
        operation_summary="Get User Sessions",
        responses={
            200: openapi.Response(
                description="Successfully retrieved user sessions",
                schema=UserSessionListSerializer,
                examples={
                    "application/json": {
                        "success": True,
                        "data": [
                            {
                                "id": "uuid-string",
                                "browser": "Mozilla Firefox",
                                "browser_display": "Mozilla Firefox",
                                "device_type": "desktop",
                                "ip_address": "224.0.1.1",
                                "location": "Québec, Canada",
                                "location_display": "Québec, Canada",
                                "country": "Canada",
                                "city": "Québec",
                                "last_activity": "2024-01-15T10:30:00Z",
                                "created_at": "2024-01-10T09:00:00Z",
                                "is_active": True,
                                "is_current_session": True,
                                "activity_status": "Current Session",
                                "login_method": "email"
                            }
                        ],
                        "count": 1
                    }
                }
            ),
            401: openapi.Response(
                description="Unauthorized - user not authenticated",
                examples={
                    "application/json": {
                        "success": False,
                        "message": "Authentication credentials were not provided."
                    }
                }
            )
        },
        tags=["Sessions"]
    )
    def get(self, request):
        """Get all active sessions for the user"""
        from ...models import UserSession
        
        # Get all active sessions for the user
        sessions = UserSession.objects.filter(
            user=request.user,
            is_active=True
        ).order_by('-last_activity')
        
        serializer = UserSessionSerializer(sessions, many=True, context={'request': request})
        
        return Response({
            'success': True,
            'data': serializer.data,
            'count': len(sessions)
        })


class LogoutSessionView(APIView):
    """API view for logging out a specific session"""
    permission_classes = [IsAuthenticated]
    
    @swagger_auto_schema(
        operation_description="Log out a specific session by session ID",
        operation_summary="Logout Specific Session",
        request_body=LogoutSessionSerializer,
        responses={
            200: openapi.Response(
                description="Session logged out successfully",
                examples={
                    "application/json": {
                        "success": True,
                        "message": "Session logged out successfully."
                    }
                }
            ),
            400: openapi.Response(
                description="Bad request - validation errors",
                examples={
                    "application/json": {
                        "success": False,
                        "errors": {
                            "session_id": ["This field is required."]
                        }
                    }
                }
            ),
            404: openapi.Response(
                description="Session not found",
                examples={
                    "application/json": {
                        "success": False,
                        "message": "Session not found."
                    }
                }
            ),
            403: openapi.Response(
                description="Forbidden - cannot log out current session",
                examples={
                    "application/json": {
                        "success": False,
                        "message": "Cannot log out current session."
                    }
                }
            )
        },
        tags=["Sessions"]
    )
    def post(self, request):
        """Log out a specific session"""
        from ...models import UserSession
        
        serializer = LogoutSessionSerializer(data=request.data)
        if serializer.is_valid():
            session_id = serializer.validated_data['session_id']
            
            try:
                session = UserSession.objects.get(
                    id=session_id,
                    user=request.user,
                    is_active=True
                )
                
                # Check if this is the current session
                if session.session_key == request.session.session_key:
                    return Response({
                        'success': False,
                        'message': 'Cannot log out current session.'
                    }, status=status.HTTP_403_FORBIDDEN)
                
                # Mark session as inactive
                session.mark_inactive()
                
                # If session has a refresh token, invalidate it
                if session.refresh_token:
                    try:
                        from rest_framework_simplejwt.tokens import RefreshToken
                        token = RefreshToken(session.refresh_token)
                        token.blacklist()
                    except Exception:
                        # Token might already be invalid, continue
                        pass
                
                return Response({
                    'success': True,
                    'message': 'Session logged out successfully.'
                })
                
            except UserSession.DoesNotExist:
                return Response({
                    'success': False,
                    'message': 'Session not found.'
                }, status=status.HTTP_404_NOT_FOUND)
        
        return Response({
            'success': False,
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


class LogoutAllSessionsView(APIView):
    """API view for logging out all sessions except current"""
    permission_classes = [IsAuthenticated]
    
    @swagger_auto_schema(
        operation_description="Log out all sessions except the current one",
        operation_summary="Logout All Sessions",
        request_body=LogoutAllSessionsSerializer,
        responses={
            200: openapi.Response(
                description="All sessions logged out successfully",
                examples={
                    "application/json": {
                        "success": True,
                        "message": "All other sessions have been logged out successfully."
                    }
                }
            ),
            400: openapi.Response(
                description="Bad request - validation errors",
                examples={
                    "application/json": {
                        "success": False,
                        "errors": {
                            "confirm": ["You must confirm to log out all sessions."]
                        }
                    }
                }
            ),
            401: openapi.Response(
                description="Unauthorized - user not authenticated",
                examples={
                    "application/json": {
                        "success": False,
                        "message": "Authentication credentials were not provided."
                    }
                }
            )
        },
        tags=["Sessions"]
    )
    def post(self, request):
        """Log out all sessions except current"""
        from ...models import UserSession
        
        serializer = LogoutAllSessionsSerializer(data=request.data)
        if serializer.is_valid():
            # Get all active sessions except current
            other_sessions = UserSession.objects.filter(
                user=request.user,
                is_active=True
            ).exclude(session_key=request.session.session_key)
            
            # Mark all other sessions as inactive
            for session in other_sessions:
                session.mark_inactive()
                
                # Invalidate refresh tokens
                if session.refresh_token:
                    try:
                        from rest_framework_simplejwt.tokens import RefreshToken
                        token = RefreshToken(session.refresh_token)
                        token.blacklist()
                        token.delete()
                    except Exception:
                        # Token might already be invalid, continue
                        pass
            
            return Response({
                'success': True,
                'message': f'All other sessions have been logged out successfully. ({other_sessions.count()} sessions affected)'
            })
        
        return Response({
            'success': False,
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


class ChangePasswordView(APIView):
    """API view for authenticated users to change their password"""
    permission_classes = [IsAuthenticated]
    
    @swagger_auto_schema(
        operation_description="Change password for authenticated user (requires current password verification)",
        operation_summary="Change Password",
        request_body=ChangePasswordSerializer,
        responses={
            200: openapi.Response(
                description="Password changed successfully",
                examples={
                    "application/json": {
                        "success": True,
                        "message": "Password changed successfully. Please login again with your new password."
                    }
                }
            ),
            400: openapi.Response(
                description="Bad request - validation errors or incorrect current password",
                examples={
                    "application/json": {
                        "success": False,
                        "message": "Current password is incorrect."
                    }
                }
            ),
            401: openapi.Response(
                description="Unauthorized - user not authenticated",
                examples={
                    "application/json": {
                        "success": False,
                        "message": "Authentication credentials were not provided."
                    }
                }
            )
        },
        tags=["Authentication"]
    )
    def post(self, request):
        """Change user password"""
        serializer = ChangePasswordSerializer(data=request.data)
        if serializer.is_valid():
            current_password = serializer.validated_data['current_password']
            new_password = serializer.validated_data['new_password']
            
            # Verify current password
            if not request.user.check_password(current_password):
                return Response({
                    'success': False,
                    'message': 'Current password is incorrect.'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Update password
            request.user.set_password(new_password)
            request.user.save()
            
            # Invalidate all existing sessions for security
            try:
                from ...models import UserSession
                UserSession.objects.filter(user=request.user).update(is_active=False)
            except Exception as e:
                # Log the error but don't fail the password change
                print(f"Failed to invalidate sessions: {e}")
            
            return Response({
                'success': True,
                'message': 'Password changed successfully. Please login again with your new password.'
            })
        
        return Response({
            'success': False,
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


