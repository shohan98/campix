from django.db import models
from django.contrib.auth import get_user_model
from apps.core.models import BaseModel
import uuid


class AdPlatform(BaseModel):
    """
    Model for advertising platforms
    """
    name = models.CharField(max_length=100, unique=True)
    platform_type = models.CharField(max_length=50, choices=[
        ('social', 'Social Media'),
        ('search', 'Search Engine'),
        ('display', 'Display Network'),
        ('video', 'Video Platform'),
        ('other', 'Other'),
    ])
    api_endpoint = models.URLField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    features = models.JSONField(default=list, blank=True)
    rate_limits = models.JSONField(default=dict, blank=True)
    
    class Meta:
        verbose_name = 'Ad Platform'
        verbose_name_plural = 'Ad Platforms'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class AdAccount(BaseModel):
    """
    Model for advertising accounts
    """
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, related_name='ad_accounts')
    platform = models.ForeignKey(AdPlatform, on_delete=models.CASCADE, related_name='accounts')
    account_name = models.CharField(max_length=200)
    account_id = models.CharField(max_length=100, unique=True)
    account_type = models.CharField(max_length=50, choices=[
        ('business', 'Business'),
        ('personal', 'Personal'),
        ('agency', 'Agency'),
        ('partner', 'Partner'),
    ])
    status = models.CharField(max_length=20, choices=[
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('suspended', 'Suspended'),
        ('pending_review', 'Pending Review'),
    ], default='active')
    
    # API credentials
    api_key = models.CharField(max_length=500, blank=True)
    api_secret = models.CharField(max_length=500, blank=True)
    access_token = models.TextField(blank=True)
    refresh_token = models.TextField(blank=True)
    token_expires_at = models.DateTimeField(null=True, blank=True)
    
    # Account settings
    timezone = models.CharField(max_length=50, default='UTC')
    currency = models.CharField(max_length=3, default='USD')
    language = models.CharField(max_length=10, default='en')
    
    # Performance metrics
    total_spend = models.DecimalField(max_digits=15, decimal_places=2, default=0.00)
    total_impressions = models.BigIntegerField(default=0)
    total_clicks = models.BigIntegerField(default=0)
    total_conversions = models.BigIntegerField(default=0)
    
    # Sync settings
    auto_sync = models.BooleanField(default=True)
    sync_frequency = models.CharField(max_length=20, choices=[
        ('hourly', 'Hourly'),
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('manual', 'Manual'),
    ], default='daily')
    last_sync = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'Ad Account'
        verbose_name_plural = 'Ad Accounts'
        ordering = ['-created_at']
        unique_together = ['user', 'platform', 'account_id']
    
    def __str__(self):
        return f"{self.account_name} - {self.platform.name} - {self.user.email}"
    
    def is_token_expired(self):
        """Check if access token is expired"""
        from django.utils import timezone
        if self.token_expires_at:
            return timezone.now() > self.token_expires_at
        return True
    
    def get_platform_name(self):
        """Get platform name"""
        return self.platform.name


class AdAccountPermission(BaseModel):
    """
    Model for ad account permissions
    """
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, related_name='ad_account_permissions')
    ad_account = models.ForeignKey(AdAccount, on_delete=models.CASCADE, related_name='permissions')
    permission_level = models.CharField(max_length=50, choices=[
        ('view', 'View Only'),
        ('edit', 'Edit'),
        ('admin', 'Admin'),
        ('owner', 'Owner'),
    ], default='view')
    is_active = models.BooleanField(default=True)
    granted_by = models.ForeignKey(get_user_model(), on_delete=models.SET_NULL, null=True, blank=True, related_name='granted_permissions')
    granted_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'Ad Account Permission'
        verbose_name_plural = 'Ad Account Permissions'
        unique_together = ['user', 'ad_account']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.email} - {self.ad_account.account_name} - {self.permission_level}"
    
    def is_expired(self):
        """Check if permission is expired"""
        from django.utils import timezone
        if self.expires_at:
            return timezone.now() > self.expires_at
        return False


class AdAccountSyncLog(BaseModel):
    """
    Model for tracking ad account synchronization
    """
    ad_account = models.ForeignKey(AdAccount, on_delete=models.CASCADE, related_name='sync_logs')
    sync_type = models.CharField(max_length=50, choices=[
        ('full', 'Full Sync'),
        ('incremental', 'Incremental Sync'),
        ('campaigns', 'Campaigns Only'),
        ('performance', 'Performance Only'),
    ])
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('partial', 'Partial Success'),
    ])
    start_time = models.DateTimeField()
    end_time = models.DateTimeField(null=True, blank=True)
    duration = models.DurationField(null=True, blank=True)
    
    # Sync results
    records_processed = models.IntegerField(default=0)
    records_created = models.IntegerField(default=0)
    records_updated = models.IntegerField(default=0)
    records_failed = models.IntegerField(default=0)
    
    # Error details
    error_message = models.TextField(blank=True)
    error_details = models.JSONField(default=dict, blank=True)
    
    class Meta:
        verbose_name = 'Ad Account Sync Log'
        verbose_name_plural = 'Ad Account Sync Logs'
        ordering = ['-start_time']
    
    def __str__(self):
        return f"{self.ad_account.account_name} - {self.sync_type} - {self.status}"
    
    def calculate_duration(self):
        """Calculate sync duration"""
        if self.start_time and self.end_time:
            return self.end_time - self.start_time
        return None 