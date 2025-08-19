from django.db import models
from django.contrib.auth import get_user_model
from apps.core.models import BaseModel
import uuid


class Campaign(BaseModel):
    """
    Model for managing advertising campaigns
    """
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=[
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('paused', 'Paused'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ], default='draft')
    budget = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    start_date = models.DateTimeField(null=True, blank=True)
    end_date = models.DateTimeField(null=True, blank=True)
    target_audience = models.JSONField(default=dict, blank=True)
    platform = models.CharField(max_length=50, choices=[
        ('facebook', 'Facebook'),
        ('google', 'Google'),
        ('instagram', 'Instagram'),
        ('linkedin', 'LinkedIn'),
        ('twitter', 'Twitter'),
        ('tiktok', 'TikTok'),
    ])
    is_ai_optimized = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = 'Campaign'
        verbose_name_plural = 'Campaigns'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.user.email}"


class CampaignAd(BaseModel):
    """
    Model for individual ads within campaigns
    """
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, related_name='ads')
    title = models.CharField(max_length=100)
    description = models.TextField()
    image_url = models.URLField(blank=True, null=True)
    video_url = models.URLField(blank=True, null=True)
    call_to_action = models.CharField(max_length=50, choices=[
        ('learn_more', 'Learn More'),
        ('shop_now', 'Shop Now'),
        ('sign_up', 'Sign Up'),
        ('download', 'Download'),
        ('contact_us', 'Contact Us'),
    ])
    status = models.CharField(max_length=20, choices=[
        ('active', 'Active'),
        ('paused', 'Paused'),
        ('inactive', 'Inactive'),
    ], default='active')
    
    class Meta:
        verbose_name = 'Campaign Ad'
        verbose_name_plural = 'Campaign Ads'
    
    def __str__(self):
        return f"{self.title} - {self.campaign.name}"


class CampaignPerformance(BaseModel):
    """
    Model for tracking campaign performance metrics
    """
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, related_name='performance')
    impressions = models.IntegerField(default=0)
    clicks = models.IntegerField(default=0)
    conversions = models.IntegerField(default=0)
    spend = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    ctr = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    cpc = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    cpm = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    roas = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    date = models.DateField()
    
    class Meta:
        verbose_name = 'Campaign Performance'
        verbose_name_plural = 'Campaign Performances'
        unique_together = ['campaign', 'date']
    
    def __str__(self):
        return f"{self.campaign.name} - {self.date}"


class CampaignFilter(BaseModel):
    """
    Model for campaign filtering and segmentation
    """
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, related_name='filters')
    filter_type = models.CharField(max_length=50, choices=[
        ('location', 'Location'),
        ('age', 'Age'),
        ('gender', 'Gender'),
        ('interests', 'Interests'),
        ('behavior', 'Behavior'),
        ('custom', 'Custom'),
    ])
    filter_value = models.JSONField()
    is_active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = 'Campaign Filter'
        verbose_name_plural = 'Campaign Filters'
    
    def __str__(self):
        return f"{self.campaign.name} - {self.filter_type}" 