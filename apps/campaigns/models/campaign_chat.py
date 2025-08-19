from django.db import models
from django.contrib.auth import get_user_model
from apps.core.models import BaseModel
from apps.campaigns.models.campaign import Campaign
import uuid


class CampaignChat(BaseModel):
    """
    Model for storing campaign chat history
    """
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE)
    message = models.TextField()
    response = models.TextField()
    json_data = models.JSONField(default=dict, blank=True)
    type = models.CharField(max_length=20, choices=[
        ('link', 'Link'),
        ('product_description', 'Product Description'),
        ('platform_choice', 'Platform Choice'),
        ('post_creation_choice', 'Post Creation Choice'),
        ('campaign_objectives', 'Campaign Objectives'),
        ('other', 'Other'),
    ])
    
    class Meta:
        verbose_name = 'Campaign Chat'
        verbose_name_plural = 'Campaign Chats'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.campaign.name} - {self.user.email}"
