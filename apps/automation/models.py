from django.db import models
from django.contrib.auth import get_user_model
from apps.core.models import BaseModel
import uuid


class AutomationWorkflow(BaseModel):
    """
    Model for managing automation workflows
    """
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    trigger_type = models.CharField(max_length=50, choices=[
        ('time_based', 'Time Based'),
        ('event_based', 'Event Based'),
        ('condition_based', 'Condition Based'),
        ('manual', 'Manual'),
    ])
    trigger_conditions = models.JSONField(default=dict, blank=True)
    actions = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)
    last_executed = models.DateTimeField(null=True, blank=True)
    execution_count = models.IntegerField(default=0)
    
    class Meta:
        verbose_name = 'Automation Workflow'
        verbose_name_plural = 'Automation Workflows'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.user.email}"


class AutomationRule(BaseModel):
    """
    Model for individual automation rules
    """
    workflow = models.ForeignKey(AutomationWorkflow, on_delete=models.CASCADE, related_name='rules')
    name = models.CharField(max_length=100)
    condition_type = models.CharField(max_length=50, choices=[
        ('if', 'If'),
        ('else_if', 'Else If'),
        ('else', 'Else'),
    ])
    condition_field = models.CharField(max_length=100)
    condition_operator = models.CharField(max_length=20, choices=[
        ('equals', 'Equals'),
        ('not_equals', 'Not Equals'),
        ('greater_than', 'Greater Than'),
        ('less_than', 'Less Than'),
        ('contains', 'Contains'),
        ('not_contains', 'Not Contains'),
    ])
    condition_value = models.TextField()
    actions = models.JSONField(default=list, blank=True)
    priority = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = 'Automation Rule'
        verbose_name_plural = 'Automation Rules'
        ordering = ['priority']
    
    def __str__(self):
        return f"{self.name} - {self.workflow.name}"


class AutomationExecution(BaseModel):
    """
    Model for tracking automation rule executions
    """
    workflow = models.ForeignKey(AutomationWorkflow, on_delete=models.CASCADE, related_name='executions')
    rule = models.ForeignKey(AutomationRule, on_delete=models.CASCADE, related_name='executions', null=True, blank=True)
    status = models.CharField(max_length=20, choices=[
        ('success', 'Success'),
        ('failed', 'Failed'),
        ('partial', 'Partial Success'),
    ])
    input_data = models.JSONField(default=dict, blank=True)
    output_data = models.JSONField(default=dict, blank=True)
    error_message = models.TextField(blank=True)
    execution_time = models.DurationField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'Automation Execution'
        verbose_name_plural = 'Automation Executions'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.workflow.name} - {self.status} - {self.created_at}"


class AITrainingData(BaseModel):
    """
    Model for storing AI training data
    """
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE)
    data_type = models.CharField(max_length=50, choices=[
        ('campaign_performance', 'Campaign Performance'),
        ('user_behavior', 'User Behavior'),
        ('ad_creative', 'Ad Creative'),
        ('audience_data', 'Audience Data'),
    ])
    data_content = models.JSONField()
    quality_score = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    is_verified = models.BooleanField(default=False)
    tags = models.JSONField(default=list, blank=True)
    
    class Meta:
        verbose_name = 'AI Training Data'
        verbose_name_plural = 'AI Training Data'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.data_type} - {self.user.email}"


class AIPrediction(BaseModel):
    """
    Model for storing AI predictions and recommendations
    """
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE)
    prediction_type = models.CharField(max_length=50, choices=[
        ('campaign_performance', 'Campaign Performance'),
        ('audience_targeting', 'Audience Targeting'),
        ('budget_optimization', 'Budget Optimization'),
        ('creative_optimization', 'Creative Optimization'),
    ])
    input_data = models.JSONField()
    prediction_result = models.JSONField()
    confidence_score = models.DecimalField(max_digits=3, decimal_places=2)
    model_version = models.CharField(max_length=50, blank=True)
    is_implemented = models.BooleanField(default=False)
    feedback_score = models.IntegerField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'AI Prediction'
        verbose_name_plural = 'AI Predictions'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.prediction_type} - {self.user.email} - {self.confidence_score}" 