from django.db import models
from django.contrib.auth import get_user_model
from apps.core.models import BaseModel
import uuid


class AdCampaign(BaseModel):
    """
    Model for advertising campaigns from external platforms
    """
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, related_name='ad_campaigns')
    platform_campaign_id = models.CharField(max_length=100, unique=True)
    platform = models.CharField(max_length=50, choices=[
        ('facebook', 'Facebook'),
        ('google', 'Google'),
        ('instagram', 'Instagram'),
        ('linkedin', 'LinkedIn'),
        ('twitter', 'Twitter'),
        ('tiktok', 'TikTok'),
    ])
    campaign_name = models.CharField(max_length=200)
    campaign_type = models.CharField(max_length=50, choices=[
        ('awareness', 'Awareness'),
        ('consideration', 'Consideration'),
        ('conversion', 'Conversion'),
        ('app_install', 'App Install'),
        ('video_views', 'Video Views'),
        ('lead_generation', 'Lead Generation'),
    ])
    status = models.CharField(max_length=20, choices=[
        ('active', 'Active'),
        ('paused', 'Paused'),
        ('completed', 'Completed'),
        ('archived', 'Archived'),
        ('error', 'Error'),
        ('draft', 'Draft'),
        ('cancelled', 'Cancelled'),
        ('pending_review', 'Pending Review'),
    ])
    
    # Budget and targeting
    budget = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    daily_budget = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    target_audience = models.JSONField(default=dict, blank=True)
    geographic_targeting = models.JSONField(default=dict, blank=True)
    
    # Performance metrics
    impressions = models.IntegerField(default=0)
    clicks = models.IntegerField(default=0)
    conversions = models.IntegerField(default=0)
    spend = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    # Dates
    start_date = models.DateTimeField(null=True, blank=True)
    end_date = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'Ad Campaign'
        verbose_name_plural = 'Ad Campaigns'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.campaign_name} - {self.platform} - {self.user.email}"


class AdGroup(BaseModel):
    """
    Model for ad groups within campaigns
    """
    campaign = models.ForeignKey(AdCampaign, on_delete=models.CASCADE, related_name='ad_groups')
    platform_ad_group_id = models.CharField(max_length=100, unique=True)
    ad_group_name = models.CharField(max_length=200)
    status = models.CharField(max_length=20, choices=[
        ('active', 'Active'),
        ('paused', 'Paused'),
        ('deleted', 'Deleted'),
    ])
    
    # Targeting
    targeting_criteria = models.JSONField(default=dict, blank=True)
    bid_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Performance metrics
    impressions = models.IntegerField(default=0)
    clicks = models.IntegerField(default=0)
    conversions = models.IntegerField(default=0)
    spend = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    class Meta:
        verbose_name = 'Ad Group'
        verbose_name_plural = 'Ad Groups'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.ad_group_name} - {self.campaign.campaign_name}"


class Ad(BaseModel):
    """
    Model for individual advertisements
    """
    ad_group = models.ForeignKey(AdGroup, on_delete=models.CASCADE, related_name='ads')
    platform_ad_id = models.CharField(max_length=100, unique=True)
    ad_name = models.CharField(max_length=200)
    ad_type = models.CharField(max_length=50, choices=[
        ('text', 'Text Ad'),
        ('image', 'Image Ad'),
        ('video', 'Video Ad'),
        ('carousel', 'Carousel Ad'),
        ('responsive', 'Responsive Ad'),
        ('dynamic', 'Dynamic Ad'),
    ])
    status = models.CharField(max_length=20, choices=[
        ('active', 'Active'),
        ('paused', 'Paused'),
        ('disapproved', 'Disapproved'),
        ('deleted', 'Deleted'),
    ])
    
    # Ad content
    headline = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    display_url = models.URLField(blank=True, null=True)
    final_url = models.URLField(blank=True, null=True)
    
    # Media assets
    image_url = models.URLField(blank=True, null=True)
    video_url = models.URLField(blank=True, null=True)
    thumbnail_url = models.URLField(blank=True, null=True)
    
    # Performance metrics
    impressions = models.IntegerField(default=0)
    clicks = models.IntegerField(default=0)
    conversions = models.IntegerField(default=0)
    spend = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    ctr = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    cpc = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    # Quality metrics
    quality_score = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    relevance_score = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    
    class Meta:
        verbose_name = 'Ad'
        verbose_name_plural = 'Ads'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.ad_name} - {self.ad_group.ad_group_name}"
    
    def calculate_ctr(self):
        """Calculate click-through rate"""
        if self.impressions > 0:
            return (self.clicks / self.impressions) * 100
        return 0.00


class AdMetrics(BaseModel):
    """
    Model for daily ad performance metrics
    """
    ad = models.ForeignKey(Ad, on_delete=models.CASCADE, related_name='metrics')
    date = models.DateField()
    
    # Basic metrics
    impressions = models.IntegerField(default=0)
    clicks = models.IntegerField(default=0)
    conversions = models.IntegerField(default=0)
    spend = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    # Calculated metrics
    ctr = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    cpc = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    cpm = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    # Conversion metrics
    conversion_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    cost_per_conversion = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    # Quality metrics
    quality_score = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    relevance_score = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    
    # Additional platform-specific metrics
    reach = models.IntegerField(default=0)
    frequency = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    video_views = models.IntegerField(default=0)
    video_view_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    
    class Meta:
        verbose_name = 'Ad Metrics'
        verbose_name_plural = 'Ad Metrics'
        unique_together = ['ad', 'date']
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.ad.ad_name} - {self.date}"
    
    def calculate_metrics(self):
        """Calculate derived metrics"""
        if self.impressions > 0:
            self.ctr = (self.clicks / self.impressions) * 100
            self.cpm = (self.spend / self.impressions) * 1000
        
        if self.clicks > 0:
            self.cpc = self.spend / self.clicks
        
        if self.impressions > 0:
            self.conversion_rate = (self.conversions / self.impressions) * 100
        
        if self.conversions > 0:
            self.cost_per_conversion = self.spend / self.conversions


class AdServiceLog(BaseModel):
    """
    Model for logging ad service operations
    """
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, related_name='ad_service_logs')
    operation_type = models.CharField(max_length=50, choices=[
        ('sync', 'Data Sync'),
        ('create', 'Create'),
        ('update', 'Update'),
        ('delete', 'Delete'),
        ('pause', 'Pause'),
        ('resume', 'Resume'),
        ('optimize', 'Optimize'),
    ])
    platform = models.CharField(max_length=50, choices=[
        ('facebook', 'Facebook'),
        ('google', 'Google'),
        ('instagram', 'Instagram'),
        ('linkedin', 'LinkedIn'),
        ('twitter', 'Twitter'),
        ('tiktok', 'TikTok'),
    ])
    status = models.CharField(max_length=20, choices=[
        ('success', 'Success'),
        ('failed', 'Failed'),
        ('partial', 'Partial Success'),
        ('pending', 'Pending'),
    ])
    
    # Operation details
    target_object = models.CharField(max_length=100, blank=True)
    target_id = models.CharField(max_length=100, blank=True)
    operation_data = models.JSONField(default=dict, blank=True)
    
    # Results
    records_processed = models.IntegerField(default=0)
    records_created = models.IntegerField(default=0)
    records_updated = models.IntegerField(default=0)
    records_failed = models.IntegerField(default=0)
    
    # Error handling
    error_message = models.TextField(blank=True)
    error_details = models.JSONField(default=dict, blank=True)
    
    # Performance
    execution_time = models.DurationField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'Ad Service Log'
        verbose_name_plural = 'Ad Service Logs'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.operation_type} - {self.platform} - {self.status} - {self.user.email}" 