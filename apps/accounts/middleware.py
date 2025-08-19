from django.utils import timezone
from django.contrib.auth import get_user_model
from .services import update_session_activity

User = get_user_model()


class SessionTrackingMiddleware:
    """
    Middleware to track user session activity
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Process request
        response = self.get_response(request)
        
        # Update session activity if user is authenticated
        if hasattr(request, 'user') and request.user.is_authenticated:
            if hasattr(request, 'session') and request.session.session_key:
                try:
                    update_session_activity(request.session.session_key)
                except Exception as e:
                    # Log error but don't break the request
                    print(f"Failed to update session activity: {e}")
        
        return response 