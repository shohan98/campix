from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils import timezone
from django.core.validators import RegexValidator
from apps.core.models import BaseModel
import uuid


class UserManager(BaseUserManager):
    """Custom User Manager for email-based authentication"""
    
    def create_user(self, email, password=None, **extra_fields):
        """Create and save a regular user"""
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        if password:
            user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, password=None, **extra_fields):
        """Create and save a superuser"""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('is_email_verified', True)
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        
        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    """
    Custom User model extending Django's AbstractUser
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True, blank=False, null=False)
    
    # Phone number fields
    country_code = models.CharField(max_length=5, blank=True, null=True, help_text="Country calling code (e.g., +1, +44)")
    phone_number = models.CharField(
        max_length=15, 
        blank=True, 
        null=True,
        validators=[
            RegexValidator(
                regex=r'^\+?1?\d{9,15}$',
                message='Phone number must be entered in the format: +1234567890. Up to 15 digits allowed.'
            )
        ],
        help_text="Phone number without country code (e.g., 1234567890)"
    )
    
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True)
    profile_picture_url = models.URLField(max_length=500, blank=True, null=True, help_text="External profile picture URL from social media")
    profile_name = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    is_email_verified = models.BooleanField(default=False)
    is_phone_verified = models.BooleanField(default=False)
    token_balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    two_mfa_enabled = models.BooleanField(default=False)
    # OAuth fields
    google_id = models.CharField(max_length=100, blank=True, null=True)
    facebook_id = models.CharField(max_length=100, blank=True, null=True)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []
    
    objects = UserManager()
    
    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
    
    def __str__(self):
        return self.email
    
    @property
    def full_phone_number(self):
        """Get the complete phone number with country code"""
        if self.country_code and self.phone_number:
            return f"{self.country_code}{self.phone_number}"
        return self.phone_number
    
    @property
    def is_verified(self):
        """Check if user is verified by either email or phone"""
        return self.is_email_verified or self.is_phone_verified
    
    @property
    def profile_picture_source(self):
        """Get the profile picture source (local file or external URL)"""
        if self.profile_picture:
            return self.profile_picture.url
        elif self.profile_picture_url:
            return self.profile_picture_url
        return None
    
    def set_phone_number(self, country_code, phone_number):
        """Set phone number with proper formatting"""
        from utils.country_codes import format_phone_number
        self.country_code = country_code
        self.phone_number = phone_number
    
    def get_country_info(self):
        """Get country information based on country code"""
        if not self.country_code:
            return None
        from utils.country_codes import get_country_by_code
        return get_country_by_code(self.country_code)
    
    def update_social_profile_picture(self, url):
        """Update profile picture from social media URL"""
        if url and url.startswith('http'):
            self.profile_picture_url = url
            # Clear local profile picture if setting external URL
            if self.profile_picture:
                self.profile_picture.delete(save=False)
                self.profile_picture = None
            self.save(update_fields=['profile_picture_url', 'profile_picture'])
        return self
    
    def clear_profile_picture(self):
        """Clear both local and external profile pictures"""
        if self.profile_picture:
            self.profile_picture.delete(save=False)
            self.profile_picture = None
        self.profile_picture_url = None
        self.save(update_fields=['profile_picture', 'profile_picture_url'])
        return self


class EmailVerification(BaseModel):
    """
    Model for email verification codes
    """
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE)
    email = models.EmailField()
    code = models.CharField(max_length=6)
    is_used = models.BooleanField(default=False)
    expires_at = models.DateTimeField()
    
    class Meta:
        verbose_name = 'Email Verification'
        verbose_name_plural = 'Email Verifications'
    
    def is_expired(self):
        return timezone.now() > self.expires_at


class PhoneVerification(BaseModel):
    """
    Model for phone verification codes
    """
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=15)
    code = models.CharField(max_length=6)
    is_used = models.BooleanField(default=False)
    expires_at = models.DateTimeField()
    
    class Meta:
        verbose_name = 'Phone Verification'
        verbose_name_plural = 'Phone Verifications'
    
    def is_expired(self):
        return timezone.now() > self.expires_at


class PasswordReset(BaseModel):
    """
    Model for password reset tokens
    """
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE)
    email = models.EmailField()
    token = models.CharField(max_length=100, unique=True)
    is_used = models.BooleanField(default=False)
    expires_at = models.DateTimeField()
    
    class Meta:
        verbose_name = 'Password Reset'
        verbose_name_plural = 'Password Resets'
    
    def is_expired(self):
        return timezone.now() > self.expires_at


class UserSession(BaseModel):
    """
    Model for tracking user sessions across different devices and browsers
    """
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='sessions')
    session_key = models.CharField(max_length=40, unique=True, help_text="Django session key")
    refresh_token = models.CharField(max_length=255, blank=True, null=True, help_text="JWT refresh token")
    
    # Device and browser information
    browser = models.CharField(max_length=100, blank=True, help_text="Browser name and version")
    device_type = models.CharField(max_length=50, blank=True, help_text="Device type (desktop, mobile, tablet)")
    user_agent = models.TextField(blank=True, help_text="Full user agent string")
    
    # Location and network information
    ip_address = models.GenericIPAddressField(blank=True, null=True, help_text="IP address of the session")
    location = models.CharField(max_length=200, blank=True, help_text="Geographic location (city, country)")
    country = models.CharField(max_length=100, blank=True, help_text="Country name")
    city = models.CharField(max_length=100, blank=True, help_text="City name")
    
    # Session status and activity
    is_active = models.BooleanField(default=True, help_text="Whether the session is currently active")
    last_activity = models.DateTimeField(auto_now=True, help_text="Last activity timestamp")
    created_at = models.DateTimeField(auto_now_add=True, help_text="Session creation timestamp")
    expires_at = models.DateTimeField(blank=True, null=True, help_text="Session expiration timestamp")
    
    # Additional metadata
    login_method = models.CharField(max_length=50, default='email', help_text="Login method used (email, google, facebook)")
    
    class Meta:
        verbose_name = 'User Session'
        verbose_name_plural = 'User Sessions'
        ordering = ['-last_activity']
        indexes = [
            models.Index(fields=['user', 'is_active']),
            models.Index(fields=['session_key']),
            models.Index(fields=['last_activity']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.browser} ({self.ip_address})"
    
    def is_expired(self):
        """Check if session has expired"""
        if self.expires_at:
            return timezone.now() > self.expires_at
        return False
    
    def mark_inactive(self):
        """Mark session as inactive"""
        self.is_active = False
        self.save(update_fields=['is_active', 'updated_at'])
    
    def update_activity(self):
        """Update last activity timestamp"""
        self.last_activity = timezone.now()
        self.save(update_fields=['last_activity', 'updated_at'])
    
    def get_location_display(self):
        """Get formatted location display"""
        if self.city and self.country:
            return f"{self.city}, {self.country}"
        elif self.location:
            return self.location
        elif self.country:
            return self.country
        return "Unknown Location"
    
    def get_browser_display(self):
        """Get formatted browser display"""
        if self.browser:
            return self.browser
        return "Unknown Browser" 