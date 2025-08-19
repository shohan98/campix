from django.db import models
from django.contrib.auth import get_user_model
from apps.core.models import BaseModel
import uuid


class Notification(BaseModel):
    """
    Model for user notifications
    """
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(max_length=50, choices=[
        ('info', 'Information'),
        ('success', 'Success'),
        ('warning', 'Warning'),
        ('error', 'Error'),
        ('campaign_update', 'Campaign Update'),
        ('performance_alert', 'Performance Alert'),
        ('system_maintenance', 'System Maintenance'),
    ])
    priority = models.CharField(max_length=20, choices=[
        ('low', 'Low'),
        ('normal', 'Normal'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ], default='normal')
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    action_url = models.URLField(blank=True, null=True)
    action_text = models.CharField(max_length=100, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.user.email}"
    
    def mark_as_read(self):
        """Mark notification as read"""
        from django.utils import timezone
        self.is_read = True
        self.read_at = timezone.now()
        self.save()


class NotificationPreference(BaseModel):
    """
    Model for user notification preferences
    """
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, related_name='notification_preferences')
    notification_type = models.CharField(max_length=50, choices=[
        ('email', 'Email'),
        ('push', 'Push Notification'),
        ('sms', 'SMS'),
        ('in_app', 'In-App'),
    ])
    category = models.CharField(max_length=50, choices=[
        ('campaign_updates', 'Campaign Updates'),
        ('performance_alerts', 'Performance Alerts'),
        ('system_notifications', 'System Notifications'),
        ('marketing', 'Marketing'),
        ('security', 'Security'),
    ])
    is_enabled = models.BooleanField(default=True)
    frequency = models.CharField(max_length=20, choices=[
        ('immediate', 'Immediate'),
        ('hourly', 'Hourly'),
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('never', 'Never'),
    ], default='immediate')
    quiet_hours_start = models.TimeField(null=True, blank=True)
    quiet_hours_end = models.TimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'Notification Preference'
        verbose_name_plural = 'Notification Preferences'
        unique_together = ['user', 'notification_type', 'category']
    
    def __str__(self):
        return f"{self.user.email} - {self.category} - {self.notification_type}"


class NotificationTemplate(BaseModel):
    """
    Model for notification templates
    """
    name = models.CharField(max_length=100, unique=True)
    title_template = models.CharField(max_length=200)
    message_template = models.TextField()
    notification_type = models.CharField(max_length=50, choices=[
        ('info', 'Information'),
        ('success', 'Success'),
        ('warning', 'Warning'),
        ('error', 'Error'),
        ('campaign_update', 'Campaign Update'),
        ('performance_alert', 'Performance Alert'),
        ('system_maintenance', 'System Maintenance'),
    ])
    variables = models.JSONField(default=list, blank=True, help_text="List of variables that can be used in the template")
    is_active = models.BooleanField(default=True)
    version = models.CharField(max_length=20, default='1.0')
    
    class Meta:
        verbose_name = 'Notification Template'
        verbose_name_plural = 'Notification Templates'
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} v{self.version}"


class NotificationLog(BaseModel):
    """
    Model for logging notification delivery attempts
    """
    notification = models.ForeignKey(Notification, on_delete=models.CASCADE, related_name='delivery_logs')
    delivery_method = models.CharField(max_length=50, choices=[
        ('email', 'Email'),
        ('push', 'Push Notification'),
        ('sms', 'SMS'),
        ('in_app', 'In-App'),
    ])
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('partial', 'Partial Success'),
    ])
    attempt_count = models.IntegerField(default=1)
    error_message = models.TextField(blank=True)
    delivery_time = models.DateTimeField(null=True, blank=True)
    recipient_address = models.CharField(max_length=255, blank=True)
    
    class Meta:
        verbose_name = 'Notification Log'
        verbose_name_plural = 'Notification Logs'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.notification.title} - {self.delivery_method} - {self.status}" 