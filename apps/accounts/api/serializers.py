from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.core.validators import EmailValidator
from utils.country_codes import get_all_country_codes, validate_phone_number, get_country_by_code
from apps.accounts.models import UserSession

User = get_user_model()


class CountryCodeSerializer(serializers.Serializer):
    """Serializer for country codes list"""
    name = serializers.CharField(help_text="Full country name (e.g., United States)")
    iso = serializers.CharField(help_text="ISO country code (e.g., US)")
    code = serializers.CharField(help_text="Country calling code (e.g., +1)")


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration with email verification"""
    password = serializers.CharField(
        write_only=True, 
        min_length=8,
        help_text="Password must be at least 8 characters long"
    )
    password_confirm = serializers.CharField(
        write_only=True,
        help_text="Confirm your password"
    )
    country_code = serializers.CharField(
        max_length=5, 
        required=False, 
        allow_blank=True,
        help_text="Country calling code (e.g., +1, +44)"
    )
    phone_number = serializers.CharField(
        max_length=15, 
        required=False, 
        allow_blank=True,
        help_text="Phone number without country code (e.g., 1234567890)"
    )
    
    class Meta:
        model = User
        fields = [
            'id', 'email', 'password', 'password_confirm',
            'first_name', 'last_name', 'country_code', 'phone_number',
            'country', 'profile_picture', 'profile_picture_url'
        ]
        extra_kwargs = {
            'email': {
                'required': True,
                'help_text': 'Valid email address (required)'
            },
            'first_name': {
                'required': False,
                'help_text': 'User first name (optional)'
            },
            'last_name': {
                'required': False,
                'help_text': 'User last name (optional)'
            },
            'country': {
                'help_text': 'Country name (optional)'
            },
            'profile_name': {
                'help_text': 'Display name for profile (optional)'
            },
            'profile_picture': {
                'help_text': 'Profile picture image file (optional)'
            },
            'profile_picture_url': {
                'help_text': 'External profile picture URL from social media (optional)'
            }
        }
    
    def validate_email(self, value):
        """Validate email format and uniqueness"""
        email_validator = EmailValidator()
        try:
            email_validator(value)
        except:
            raise serializers.ValidationError("Enter a valid email address.")
        
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        
        return value
    
    
    def validate(self, attrs):
        """Validate password confirmation and phone number"""
        password = attrs.get('password')
        password_confirm = attrs.get('password_confirm')
        
        if password != password_confirm:
            raise serializers.ValidationError("Passwords don't match.")
        
        # Validate phone number if provided
        country_code = attrs.get('country_code')
        phone_number = attrs.get('phone_number')
        
        if phone_number and not country_code:
            raise serializers.ValidationError("Country code is required when providing a phone number.")
        
        if country_code and not phone_number:
            raise serializers.ValidationError("Phone number is required when providing a country code.")
        
        if country_code and phone_number:
            # Validate country code exists
            country_info = get_country_by_code(country_code)
            if not country_info:
                raise serializers.ValidationError("Invalid country code.")
            
            # Validate phone number format
            if not validate_phone_number(phone_number):
                raise serializers.ValidationError("Invalid phone number format.")
            
            # Check if phone number already exists
            full_number = f"{country_code}{phone_number}"
            if User.objects.filter(country_code=country_code, phone_number=phone_number).exists():
                raise serializers.ValidationError("A user with this phone number already exists.")
        
        return attrs
    
    def create(self, validated_data):
        """Create user with email verification required"""
        # Remove password_confirm from validated data
        validated_data.pop('password_confirm', None)
        
        # Create user but set email verification as required
        user = User.objects.create_user(
            **validated_data,
            is_active=False,  # User must verify email before activation
            is_email_verified=False
        )
        
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    """Serializer for user profile updates"""
    country_code = serializers.CharField(
        max_length=5, 
        required=False, 
        allow_blank=True,
        help_text="Country calling code (e.g., +1, +44)"
    )
    phone_number = serializers.CharField(
        max_length=15, 
        required=False, 
        allow_blank=True,
        help_text="Phone number without country code (e.g., 1234567890)"
    )

    two_mfa_enabled = serializers.BooleanField(
        required=False,
        help_text="Enable two-factor authentication"
    )
    
    profile_picture_link = serializers.SerializerMethodField(
        help_text="Profile picture source (local file or external URL)"
    )
    
    class Meta:
        model = User
        fields = [
            'id', 'email', 'username', 'first_name', 'last_name',
            'country_code', 'phone_number', 'country', 'profile_name',
            'profile_picture_link', 'is_email_verified', 'is_phone_verified',
            'two_mfa_enabled'
        ]
        read_only_fields = ['id', 'email', 'username', 'is_email_verified', 'is_phone_verified']
        extra_kwargs = {
            'first_name': {'help_text': 'User first name'},
            'last_name': {'help_text': 'User last name'},
            'country': {'help_text': 'Country name'},
            'profile_name': {'help_text': 'Display name for profile'},
            'profile_picture': {'help_text': 'Profile picture image file'},
            'two_mfa_enabled': {'help_text': 'Two-factor authentication enabled status'}
        }
    
    def validate(self, attrs):
        """Validate phone number updates"""
        country_code = attrs.get('country_code')
        phone_number = attrs.get('phone_number')
        
        if phone_number and not country_code:
            raise serializers.ValidationError("Country code is required when providing a phone number.")
        
        if country_code and not phone_number:
            raise serializers.ValidationError("Phone number is required when providing a country code.")
        
        if country_code and phone_number:
            # Validate country code exists
            country_info = get_country_by_code(country_code)
            if not country_info:
                raise serializers.ValidationError("Invalid country code.")
            
            # Validate phone number format
            if not validate_phone_number(phone_number):
                raise serializers.ValidationError("Invalid phone number format.")
            
            # Check if phone number already exists for other users
            if User.objects.filter(country_code=country_code, phone_number=phone_number).exclude(id=self.instance.id).exists():
                raise serializers.ValidationError("A user with this phone number already exists.")
        
        
        # Clear external URL if local file is uploaded
        if attrs.get('profile_picture') and self.instance and self.instance.profile_picture_source:
            attrs['profile_picture_url'] = self.instance.profile_picture_source
        
        
        
        return attrs
    
    def get_profile_picture_link(self, obj):
        """Get the profile picture source (local file or external URL)"""
        if obj.profile_picture:
            return obj.profile_picture.url
        elif obj.profile_picture_url:
            return obj.profile_picture_url
        return None


class EmailVerificationSerializer(serializers.Serializer):
    """Serializer for email verification"""
    email = serializers.EmailField(help_text="Email address to verify")
    code = serializers.CharField(
        max_length=6, 
        min_length=6,
        help_text="6-digit verification code sent to your email"
    )


class ResendVerificationSerializer(serializers.Serializer):
    """Serializer for resending verification codes"""
    user_id = serializers.UUIDField(
        help_text="User ID to resend verification code for"
    )
    verification_type = serializers.ChoiceField(
        choices=['email', 'phone'],
        help_text="Type of verification to resend (email or phone)"
    )
    
    def validate(self, attrs):
        """Validate the verification type"""
        verification_type = attrs.get('verification_type')
        
        if verification_type not in ['email', 'phone']:
            raise serializers.ValidationError("Verification type must be either 'email' or 'phone'.")
        
        return attrs


class EmailLoginSerializer(serializers.Serializer):
    """Serializer for email login"""
    email = serializers.EmailField(help_text="Your registered email address")
    password = serializers.CharField(
        write_only=True,
        help_text="Your account password"
    )


class GoogleLoginSerializer(serializers.Serializer):
    """Serializer for Google OAuth login"""
    authorization_code = serializers.CharField(
        required=False,
        help_text="Authorization code from Google OAuth flow (required if id_token not provided)"
    )
    id_token = serializers.CharField(
        required=False,
        help_text="ID token from Google OAuth flow (required if authorization_code not provided)"
    )
    
    def validate(self, data):
        """Validate that either authorization_code or id_token is provided"""
        if not data.get('authorization_code') and not data.get('id_token'):
            raise serializers.ValidationError(
                "Either authorization_code or id_token is required."
            )
        return data


class FacebookLoginSerializer(serializers.Serializer):
    """Serializer for Facebook OAuth login"""
    authorization_code = serializers.CharField(
        required=False,
        help_text="Authorization code from Facebook OAuth flow (required if access_token not provided)"
    )
    access_token = serializers.CharField(
        required=False,
        help_text="Access token from Facebook OAuth flow (required if authorization_code not provided)"
    )
    
    def validate(self, data):
        """Validate that either authorization_code or access_token is provided"""
        if not data.get('authorization_code') and not data.get('access_token'):
            raise serializers.ValidationError(
                "Either authorization_code or access_token is required."
            )
        return data


class PhoneVerificationSerializer(serializers.Serializer):
    """Serializer for phone verification"""
    country_code = serializers.CharField(
        max_length=5,
        help_text="Country calling code (e.g., +1, +44)"
    )
    phone_number = serializers.CharField(
        max_length=15,
        help_text="Phone number without country code (e.g., 1234567890)"
    )
    code = serializers.CharField(
        max_length=6,
        help_text="6-digit verification code"
    )


class UserStatusSerializer(serializers.Serializer):
    """Serializer for user status response"""
    success = serializers.BooleanField(help_text="Operation success status")
    data = serializers.DictField(help_text="User status data")
    
    class Meta:
        fields = ['success', 'data']


class ForgotPasswordSerializer(serializers.Serializer):
    """Serializer for forgot password request"""
    email = serializers.EmailField(help_text="Your registered email address")


class ResetPasswordSerializer(serializers.Serializer):
    """Serializer for password reset"""
    token = serializers.CharField(help_text="Password reset token received via email")
    new_password = serializers.CharField(
        min_length=8,
        help_text="New password (minimum 8 characters)"
    )
    confirm_password = serializers.CharField(
        help_text="Confirm your new password"
    )
    
    def validate(self, attrs):
        """Validate password confirmation"""
        new_password = attrs.get('new_password')
        confirm_password = attrs.get('confirm_password')
        
        if new_password != confirm_password:
            raise serializers.ValidationError("Passwords don't match.")
        
        return attrs


class UserStatusDataSerializer(serializers.Serializer):
    """Serializer for user status data"""
    user_id = serializers.UUIDField(help_text="Unique user identifier")
    email = serializers.EmailField(help_text="User email address")
    username = serializers.CharField(help_text="User username")
    is_email_verified = serializers.BooleanField(help_text="Email verification status")
    is_phone_verified = serializers.BooleanField(help_text="Phone verification status")
    is_verified = serializers.BooleanField(help_text="Overall verification status")
    is_active = serializers.BooleanField(help_text="Account active status")
    country_code = serializers.CharField(help_text="Country calling code", allow_blank=True, required=False)
    phone_number = serializers.CharField(help_text="Phone number", allow_blank=True, required=False)
    full_phone_number = serializers.CharField(help_text="Complete phone number with country code", allow_blank=True, required=False)
    profile_picture_url = serializers.CharField(help_text="External profile picture URL", allow_blank=True, required=False)


class UserSessionSerializer(serializers.ModelSerializer):
    """Serializer for user session data"""
    browser_display = serializers.CharField(source='get_browser_display', read_only=True, help_text="Formatted browser name")
    location_display = serializers.CharField(source='get_location_display', read_only=True, help_text="Formatted location")
    is_current_session = serializers.SerializerMethodField(help_text="Whether this is the current user session")
    activity_status = serializers.SerializerMethodField(help_text="Activity status (Current Session, date/time, etc.)")
    ip_address = serializers.CharField(read_only=True, help_text="IP address of the session")
    
    class Meta:
        model = UserSession
        fields = [
            'id', 'browser', 'browser_display', 'device_type', 'ip_address', 
            'location', 'location_display', 'country', 'city', 'last_activity',
            'created_at', 'is_active', 'is_current_session', 'activity_status',
            'login_method'
        ]
        read_only_fields = [
            'id', 'browser_display', 'location_display', 'last_activity',
            'created_at', 'is_current_session', 'activity_status', 'ip_address'
        ]
    
    def get_is_current_session(self, obj):
        """Check if this is the current user's session"""
        request = self.context.get('request')
        if request and hasattr(request, 'session'):
            return obj.session_key == request.session.session_key
        return False
    
    def get_activity_status(self, obj):
        """Get formatted activity status"""
        from django.utils import timezone
        from datetime import timedelta
        
        now = timezone.now()
        time_diff = now - obj.last_activity
        
        # If it's the current session
        if self.get_is_current_session(obj):
            return "Current Session"
        
        # If activity was within the last hour
        if time_diff < timedelta(hours=1):
            minutes = int(time_diff.total_seconds() / 60)
            return f"{minutes} minutes ago"
        
        # If activity was within the last 24 hours
        if time_diff < timedelta(days=1):
            hours = int(time_diff.total_seconds() / 3600)
            return f"{hours} hours ago"
        
        # Format as date
        return obj.last_activity.strftime("%b %d, %Y at %I:%M %p")


class UserSessionListSerializer(serializers.Serializer):
    """Serializer for listing user sessions"""
    success = serializers.BooleanField(help_text="Operation success status")
    data = UserSessionSerializer(many=True, help_text="List of user sessions")
    count = serializers.IntegerField(help_text="Total number of sessions")
    
    class Meta:
        fields = ['success', 'data', 'count']


class LogoutSessionSerializer(serializers.Serializer):
    """Serializer for logging out a specific session"""
    session_id = serializers.UUIDField(help_text="ID of the session to log out")


class LogoutAllSessionsSerializer(serializers.Serializer):
    """Serializer for logging out all sessions except current"""
    confirm = serializers.BooleanField(
        help_text="Confirmation that user wants to log out all sessions",
        default=False
    )
    
    def validate_confirm(self, value):
        """Validate confirmation"""
        if not value:
            raise serializers.ValidationError("You must confirm to log out all sessions.")
        return value


class ChangePasswordSerializer(serializers.Serializer):
    """Serializer for authenticated user password change"""
    current_password = serializers.CharField(
        write_only=True,
        help_text="Your current password for verification"
    )
    new_password = serializers.CharField(
        min_length=8,
        help_text="New password (minimum 8 characters)"
    )
    confirm_password = serializers.CharField(
        help_text="Confirm your new password"
    )
    
    def validate(self, attrs):
        """Validate password confirmation and current password"""
        new_password = attrs.get('new_password')
        confirm_password = attrs.get('confirm_password')
        current_password = attrs.get('current_password')
        
        if new_password != confirm_password:
            raise serializers.ValidationError("New passwords don't match.")
        
        # Check if new password is same as current password
        if new_password == current_password:
            raise serializers.ValidationError("New password must be different from current password.")
        
        return attrs 