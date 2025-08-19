from django.db import models
from django.contrib.auth import get_user_model
from apps.core.models import BaseModel
import uuid


class AnalyticsDashboard(BaseModel):
    """
    Model for user analytics dashboards
    """
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, related_name='analytics_dashboards')
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    dashboard_type = models.CharField(max_length=50, choices=[
        ('campaign_performance', 'Campaign Performance'),
        ('audience_insights', 'Audience Insights'),
        ('roi_analysis', 'ROI Analysis'),
        ('creative_performance', 'Creative Performance'),
        ('custom', 'Custom Dashboard'),
    ])
    layout_config = models.JSONField(default=dict, blank=True)
    is_default = models.BooleanField(default=False)
    is_public = models.BooleanField(default=False)
    refresh_interval = models.IntegerField(default=3600, help_text="Refresh interval in seconds")
    
    class Meta:
        verbose_name = 'Analytics Dashboard'
        verbose_name_plural = 'Analytics Dashboards'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.user.email}"


class ROIConversion(BaseModel):
    """
    Model for tracking ROI and conversion metrics
    """
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, related_name='roi_conversions')
    campaign_id = models.CharField(max_length=100, blank=True)
    conversion_type = models.CharField(max_length=50, choices=[
        ('purchase', 'Purchase'),
        ('signup', 'Sign Up'),
        ('download', 'Download'),
        ('lead', 'Lead'),
        ('app_install', 'App Install'),
        ('custom', 'Custom'),
    ])
    conversion_value = models.DecimalField(max_digits=10, decimal_places=2)
    cost = models.DecimalField(max_digits=10, decimal_places=2)
    roi = models.DecimalField(max_digits=5, decimal_places=2, help_text="ROI percentage")
    conversion_date = models.DateField()
    source = models.CharField(max_length=100, blank=True)
    medium = models.CharField(max_length=100, blank=True)
    campaign = models.CharField(max_length=200, blank=True)
    
    class Meta:
        verbose_name = 'ROI Conversion'
        verbose_name_plural = 'ROI Conversions'
        ordering = ['-conversion_date']
    
    def __str__(self):
        return f"{self.conversion_type} - {self.user.email} - {self.conversion_date}"
    
    def calculate_roi(self):
        """Calculate ROI percentage"""
        if self.cost > 0:
            return ((self.conversion_value - self.cost) / self.cost) * 100
        return 0.00


class TopPerformingCampaign(BaseModel):
    """
    Model for tracking top performing campaigns
    """
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, related_name='top_performing_campaigns')
    campaign_name = models.CharField(max_length=200)
    platform = models.CharField(max_length=50, choices=[
        ('facebook', 'Facebook'),
        ('google', 'Google'),
        ('instagram', 'Instagram'),
        ('linkedin', 'LinkedIn'),
        ('twitter', 'Twitter'),
        ('tiktok', 'TikTok'),
    ])
    impressions = models.IntegerField(default=0)
    clicks = models.IntegerField(default=0)
    conversions = models.IntegerField(default=0)
    spend = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    revenue = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    ctr = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    cpc = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    roas = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    performance_date = models.DateField()
    ranking = models.IntegerField(default=0)
    
    class Meta:
        verbose_name = 'Top Performing Campaign'
        verbose_name_plural = 'Top Performing Campaigns'
        ordering = ['-performance_date', 'ranking']
        unique_together = ['user', 'campaign_name', 'performance_date']
    
    def __str__(self):
        return f"{self.campaign_name} - {self.platform} - {self.performance_date}"


class AIRecommendation(BaseModel):
    """
    Model for AI-generated recommendations
    """
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, related_name='ai_recommendations')
    recommendation_type = models.CharField(max_length=50, choices=[
        ('budget_optimization', 'Budget Optimization'),
        ('audience_targeting', 'Audience Targeting'),
        ('creative_optimization', 'Creative Optimization'),
        ('bidding_strategy', 'Bidding Strategy'),
        ('campaign_structure', 'Campaign Structure'),
        ('performance_improvement', 'Performance Improvement'),
    ])
    title = models.CharField(max_length=200)
    description = models.TextField()
    impact_score = models.DecimalField(max_digits=3, decimal_places=2, help_text="Expected impact score (0-1)")
    confidence_score = models.DecimalField(max_digits=3, decimal_places=2, help_text="AI confidence score (0-1)")
    priority = models.CharField(max_length=20, choices=[
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ], default='medium')
    is_implemented = models.BooleanField(default=False)
    implementation_date = models.DateTimeField(null=True, blank=True)
    feedback_score = models.IntegerField(null=True, blank=True, help_text="User feedback score (1-5)")
    
    class Meta:
        verbose_name = 'AI Recommendation'
        verbose_name_plural = 'AI Recommendations'
        ordering = ['-impact_score', '-confidence_score']
    
    def __str__(self):
        return f"{self.recommendation_type} - {self.title} - {self.user.email}"


class AnalyticsReport(BaseModel):
    """
    Model for generated analytics reports
    """
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, related_name='analytics_reports')
    report_name = models.CharField(max_length=200)
    report_type = models.CharField(max_length=50, choices=[
        ('campaign_summary', 'Campaign Summary'),
        ('performance_analysis', 'Performance Analysis'),
        ('roi_report', 'ROI Report'),
        ('audience_insights', 'Audience Insights'),
        ('competitive_analysis', 'Competitive Analysis'),
        ('custom_report', 'Custom Report'),
    ])
    date_range_start = models.DateField()
    date_range_end = models.DateField()
    report_data = models.JSONField(default=dict, blank=True)
    file_url = models.URLField(blank=True, null=True)
    is_scheduled = models.BooleanField(default=False)
    schedule_frequency = models.CharField(max_length=20, choices=[
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
    ], blank=True)
    recipients = models.JSONField(default=list, blank=True)
    is_sent = models.BooleanField(default=False)
    sent_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'Analytics Report'
        verbose_name_plural = 'Analytics Reports'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.report_name} - {self.user.email} - {self.date_range_start} to {self.date_range_end}" 