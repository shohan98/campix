from functools import wraps
from django.http import JsonResponse
from rest_framework import status
from rest_framework.response import Response


def require_verification(verification_type):
    """
    Decorator to require email or phone verification
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            user = request.user
            if verification_type == 'email' and not user.is_email_verified:
                return Response(
                    {'error': 'Email verification required'}, 
                    status=status.HTTP_403_FORBIDDEN
                )
            elif verification_type == 'phone' and not user.is_phone_verified:
                return Response(
                    {'error': 'Phone verification required'}, 
                    status=status.HTTP_403_FORBIDDEN
                )
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def track_user_activity(activity_type):
    """
    Decorator to track user activity
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            # Execute the view function
            response = view_func(request, *args, **kwargs)
            
            # Track activity if user is authenticated
            if request.user.is_authenticated:
                try:
                    from apps.core.models import UserActivity
                    UserActivity.objects.create(
                        user=request.user,
                        activity_type=activity_type,
                        ip_address=request.META.get('REMOTE_ADDR'),
                        user_agent=request.META.get('HTTP_USER_AGENT', ''),
                        description=f"{activity_type} activity performed"
                    )
                except Exception:
                    # Don't fail the request if activity tracking fails
                    pass
            
            return response
        return wrapper
    return decorator


def validate_token_balance(min_tokens=0):
    """
    Decorator to validate user has sufficient token balance
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            user = request.user
            if user.token_balance < min_tokens:
                return Response(
                    {'error': f'Insufficient token balance. Required: {min_tokens}, Available: {user.token_balance}'}, 
                    status=status.HTTP_402_PAYMENT_REQUIRED
                )
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator 