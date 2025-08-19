from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model

User = get_user_model()


class VerifiedUserBackend(ModelBackend):
    """
    Custom authentication backend that only allows verified users to authenticate.
    Users must verify either their email or phone number before they can log in.
    """
    
    def authenticate(self, request, email=None, password=None, **kwargs):
        """Authenticate user only if they are verified"""
        if email is None:
            email = kwargs.get(User.USERNAME_FIELD)
        
        if email is None or password is None:
            return None
        
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return None
        
        if user.check_password(password) and self.user_can_authenticate(user):
            # Check if user is verified (either email or phone)
            if user.is_verified:
                return user
            else:
                # User exists and password is correct, but not verified
                return None
        
        return None
    
    def user_can_authenticate(self, user):
        """
        Reject users with is_active=False. Custom user models that don't have
        that attribute are allowed.
        """
        is_active = getattr(user, 'is_active', None)
        return is_active or is_active is None 