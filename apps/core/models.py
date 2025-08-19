from django.db import models
import uuid


class BaseModel(models.Model):
    """
    Base model with common fields for all models
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        abstract = True
        ordering = ['-created_at']


class SearchHistory(BaseModel):
    """
    Model to track user search history
    """
    query = models.CharField(max_length=500)
    search_type = models.CharField(max_length=50, choices=[
        ('campaign', 'Campaign'),
        ('user', 'User'),
        ('general', 'General'),
    ])
    
    class Meta:
        verbose_name = 'Search History'
        verbose_name_plural = 'Search Histories'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Search: {self.query}"


class SystemSettings(BaseModel):
    """
    Model for system-wide settings and configurations
    """
    key = models.CharField(max_length=100, unique=True)
    value = models.TextField()
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = 'System Setting'
        verbose_name_plural = 'System Settings'
    
    def __str__(self):
        return self.key


class UserActivity(BaseModel):
    """
    Model to track user activities for analytics
    """
    activity_type = models.CharField(max_length=100, choices=[
        ('login', 'Login'),
        ('logout', 'Logout'),
        ('profile_update', 'Profile Update'),
        ('campaign_create', 'Campaign Create'),
        ('campaign_edit', 'Campaign Edit'),
        ('campaign_delete', 'Campaign Delete'),
        ('search', 'Search'),
        ('api_call', 'API Call'),
    ])
    description = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True)
    
    class Meta:
        verbose_name = 'User Activity'
        verbose_name_plural = 'User Activities'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Activity: {self.activity_type}" 