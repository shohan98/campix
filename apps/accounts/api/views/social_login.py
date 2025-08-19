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
    ForgotPasswordSerializer, ResetPasswordSerializer
)
from utils.country_codes import get_all_country_codes
from ...services import send_phone_verification
from ...models import PasswordReset

User = get_user_model()


class GoogleLoginView(APIView):
    """API view for Google OAuth login using authorization code flow"""
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="Login or register with Google OAuth using authorization code",
        operation_summary="Google OAuth Login",
        request_body=GoogleLoginSerializer,
        responses={
            200: openapi.Response(
                description="Google login successful",
                examples={
                    "application/json": {
                        "success": True,
                        "message": "Google login successful.",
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
                        }
                    }
                }
            ),
            400: openapi.Response(
                description="Bad request - validation errors or invalid token",
                examples={
                    "application/json": {
                        "success": False,
                        "message": "Invalid authorization code or token."
                    }
                }
            ),
            401: openapi.Response(
                description="Unauthorized - invalid OAuth credentials",
                examples={
                    "application/json": {
                        "success": False,
                        "message": "Failed to verify Google credentials."
                    }
                }
            )
        },
        tags=["Authentication"]
    )
    def post(self, request):
        """Login or register with Google OAuth using authorization code"""
        serializer = GoogleLoginSerializer(data=request.data)
        if serializer.is_valid():
            authorization_code = serializer.validated_data.get('authorization_code')
            id_token = serializer.validated_data.get('id_token')
            
            if not authorization_code and not id_token:
                return Response({
                    'success': False,
                    'message': 'Either authorization_code or id_token is required.'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            try:
                if authorization_code:
                    # Exchange authorization code for access token
                    user_info = self._exchange_authorization_code(authorization_code)
                else:
                    # Verify ID token directly
                    user_info = self._verify_id_token(id_token)
                
                if not user_info:
                    return Response({
                        'success': False,
                        'message': 'Failed to verify Google credentials.'
                    }, status=status.HTTP_401_UNAUTHORIZED)
                
                # Extract user information
                google_id = user_info.get('sub')  # Google's unique user ID
                email = user_info.get('email')
                first_name = user_info.get('given_name', '')
                last_name = user_info.get('family_name', '')
                profile_picture = user_info.get('picture', '')
                
                if not email:
                    return Response({
                        'success': False,
                        'message': 'Email is required from Google account.'
                    }, status=status.HTTP_400_BAD_REQUEST)
                
                # Find or create user
                try:
                    # Try to find existing user by Google ID or email
                    user = User.objects.get(google_id=google_id)
                except User.DoesNotExist:
                    try:
                        user = User.objects.get(email=email)
                        # Link Google ID to existing account
                        user.google_id = google_id
                        user.save()
                    except User.DoesNotExist:
                        # Create new user
                        username = f"google_{google_id[:8]}"
                        # Ensure username is unique
                        counter = 1
                        original_username = username
                        while User.objects.filter(username=username).exists():
                            username = f"{original_username}_{counter}"
                            counter += 1
                        
                        user = User.objects.create_user(
                            email=email,
                            username=username,
                            first_name=first_name,
                            last_name=last_name,
                            profile_picture_url=profile_picture,
                            google_id=google_id,
                            is_active=True,
                            is_email_verified=True  # Google accounts are pre-verified
                        )
                
                # Generate JWT tokens
                refresh = RefreshToken.for_user(user)
                
                return Response({
                    'success': True,
                    'message': 'Google login successful.',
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
                
            except Exception as e:
                print(f"Google OAuth error: {e}")
                return Response({
                    'success': False,
                    'message': 'Failed to authenticate with Google. Please try again.'
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        return Response({
            'success': False,
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    def _exchange_authorization_code(self, authorization_code):
        """Exchange authorization code for user info"""
        try:
            # Exchange authorization code for access token
            token_url = 'https://oauth2.googleapis.com/token'
            token_data = {
                'client_id': settings.GOOGLE_OAUTH2_CLIENT_ID,
                'client_secret': settings.GOOGLE_OAUTH2_CLIENT_SECRET,
                'code': authorization_code,
                'grant_type': 'authorization_code',
                'redirect_uri': settings.GOOGLE_OAUTH2_REDIRECT_URI
            }
            token_response = requests.post(token_url, data=token_data)
            token_response.raise_for_status()
            token_info = token_response.json()
            
            access_token = token_info.get('access_token')
            id_token = token_info.get('id_token')
            
            if id_token:
                # Verify ID token
                return self._verify_id_token(id_token)
            elif access_token:
                # Get user info using access token
                return self._get_user_info_with_access_token(access_token)
            else:
                return None
                
        except Exception as e:
            print(f"Error exchanging authorization code: {e}")
            return None
    
    def _verify_id_token(self, id_token):
        """Verify Google ID token and extract user info"""
        try:
            # Verify ID token with Google
            verify_url = f'https://oauth2.googleapis.com/tokeninfo?id_token={id_token}'
            response = requests.get(verify_url)
            response.raise_for_status()
            
            token_info = response.json()
            
            # Verify the token is for our app
            if token_info.get('aud') != settings.GOOGLE_OAUTH2_CLIENT_ID:
                return None
            # Verify token hasn't expired
            if 'exp' in token_info:
                import time
                if time.time() > int(token_info['exp']):
                    return None
            
            return token_info
            
        except Exception as e:
            print(f"Error verifying ID token: {e}")
            return None
    
    def _get_user_info_with_access_token(self, access_token):
        """Get user info using access token"""
        try:
            userinfo_url = 'https://www.googleapis.com/oauth2/v2/userinfo'
            headers = {'Authorization': f'Bearer {access_token}'}
            
            response = requests.get(userinfo_url, headers=headers)
            response.raise_for_status()
            
            user_info = response.json()
            
            # Add 'sub' field if not present (for consistency)
            if 'id' in user_info and 'sub' not in user_info:
                user_info['sub'] = user_info['id']
            
            return user_info
            
        except Exception as e:
            print(f"Error getting user info: {e}")
            return None


class FacebookLoginView(APIView):
    """API view for Facebook OAuth login using authorization code flow"""
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="Login or register with Facebook OAuth using authorization code",
        operation_summary="Facebook OAuth Login",
        request_body=FacebookLoginSerializer,
        responses={
            200: openapi.Response(
                description="Facebook login successful",
                examples={
                    "application/json": {
                        "success": True,
                        "message": "Facebook login successful.",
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
                        }
                    }
                }
            ),
            400: openapi.Response(
                description="Bad request - validation errors or invalid token",
                examples={
                    "application/json": {
                        "success": False,
                        "message": "Invalid authorization code or access token."
                    }
                }
            ),
            401: openapi.Response(
                description="Unauthorized - invalid OAuth credentials",
                examples={
                    "application/json": {
                        "success": False,
                        "message": "Failed to verify Facebook credentials."
                    }
                }
            )
        },
        tags=["Authentication"]
    )
    def post(self, request):
        """Login or register with Facebook OAuth using authorization code"""
        serializer = FacebookLoginSerializer(data=request.data)
        if serializer.is_valid():
            authorization_code = serializer.validated_data.get('authorization_code')
            access_token = serializer.validated_data.get('access_token')
            
            if not authorization_code and not access_token:
                return Response({
                    'success': False,
                    'message': 'Either authorization_code or access_token is required.'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            try:
                if authorization_code:
                    # Exchange authorization code for access token
                    fb_access_token = self._exchange_facebook_authorization_code(authorization_code)
                else:
                    fb_access_token = access_token
                
                if not fb_access_token:
                    return Response({
                        'success': False,
                        'message': 'Failed to verify Facebook credentials.'
                    }, status=status.HTTP_401_UNAUTHORIZED)
                
                # Get user info using access token
                user_info = self._get_facebook_user_info(fb_access_token)
                
                if not user_info:
                    return Response({
                        'success': False,
                        'message': 'Failed to get Facebook user information.'
                    }, status=status.HTTP_401_UNAUTHORIZED)
                
                # Extract user information
                facebook_id = user_info.get('id')
                email = user_info.get('email')
                first_name = user_info.get('first_name', '')
                last_name = user_info.get('last_name', '')
                profile_picture = user_info.get('picture', {}).get('data', {}).get('url', '')
                
                if not email:
                    return Response({
                        'success': False,
                        'message': 'Email is required from Facebook account.'
                    }, status=status.HTTP_400_BAD_REQUEST)
                
                # Find or create user
                try:
                    # Try to find existing user by Facebook ID or email
                    user = User.objects.get(facebook_id=facebook_id)
                except User.DoesNotExist:
                    try:
                        user = User.objects.get(email=email)
                        # Link Facebook ID to existing account
                        user.facebook_id = facebook_id
                        user.save()
                    except User.DoesNotExist:
                        # Create new user
                        username = f"fb_{facebook_id[:8]}"
                        # Ensure username is unique
                        counter = 1
                        original_username = username
                        while User.objects.filter(username=username).exists():
                            username = f"{original_username}_{counter}"
                            counter += 1
                        
                        user = User.objects.create_user(
                            email=email,
                            username=username,
                            first_name=first_name,
                            last_name=last_name,
                            profile_picture_url=profile_picture,
                            facebook_id=facebook_id,
                            is_active=True,
                            is_email_verified=True  # Facebook accounts are pre-verified
                        )
                
                # Generate JWT tokens
                refresh = RefreshToken.for_user(user)
                
                return Response({
                    'success': True,
                    'message': 'Facebook login successful.',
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
                
            except Exception as e:
                print(f"Facebook OAuth error: {e}")
                return Response({
                    'success': False,
                    'message': 'Failed to authenticate with Facebook. Please try again.'
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        return Response({
            'success': False,
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    def _exchange_facebook_authorization_code(self, authorization_code):
        """Exchange Facebook authorization code for access token"""
        try:
            token_url = 'https://graph.facebook.com/v18.0/oauth/access_token'
            token_data = {
                'client_id': settings.FACEBOOK_APP_ID,
                'client_secret': settings.FACEBOOK_APP_SECRET,
                'code': authorization_code,
                'redirect_uri': settings.FACEBOOK_OAUTH_REDIRECT_URI
            }
            
            response = requests.get(token_url, params=token_data)
            response.raise_for_status()
            
            token_info = response.json()
            return token_info.get('access_token')
            
        except Exception as e:
            print(f"Error exchanging Facebook authorization code: {e}")
            return None
    
    def _get_facebook_user_info(self, access_token):
        """Get Facebook user information using access token"""
        try:
            # Get user info
            userinfo_url = 'https://graph.facebook.com/v18.0/me'
            params = {
                'fields': 'id,email,first_name,last_name,picture',
                'access_token': access_token
            }
            
            response = requests.get(userinfo_url, params=params)
            response.raise_for_status()
            
            return response.json()
            
        except Exception as e:
            print(f"Error getting Facebook user info: {e}")
            return None

