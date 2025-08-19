from rest_framework import serializers
from ..models import AdCampaign, AdGroup, Ad, AdMetrics, AdServiceLog
from apps.ad_accounts.api.serializers import AdAccountSerializer


class AdCampaignSerializer(serializers.ModelSerializer):
    ad_account = AdAccountSerializer(read_only=True)
    
    class Meta:
        model = AdCampaign
        fields = [
            'id', 'ad_account', 'platform_campaign_id', 'name', 'status', 
            'campaign_type', 'daily_budget', 'lifetime_budget', 'start_date', 
            'end_date', 'created_at', 'updated_at', 'last_sync_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'last_sync_at']


class AdCampaignCreateSerializer(serializers.ModelSerializer):
    ad_account_id = serializers.UUIDField(write_only=True)
    
    class Meta:
        model = AdCampaign
        fields = [
            'ad_account_id', 'name', 'campaign_type', 'daily_budget', 
            'lifetime_budget', 'start_date', 'end_date'
        ]
    
    def validate_ad_account_id(self, value):
        from apps.ad_accounts.models import AdAccount
        try:
            ad_account = AdAccount.objects.get(
                id=value, 
                user=self.context['request'].user,
                status='active'
            )
            return value
        except AdAccount.DoesNotExist:
            raise serializers.ValidationError("Ad account not found, inactive, or access denied")
    
    def create(self, validated_data):
        ad_account_id = validated_data.pop('ad_account_id')
        from apps.ad_accounts.models import AdAccount
        ad_account = AdAccount.objects.get(id=ad_account_id)
        validated_data['ad_account'] = ad_account
        return super().create(validated_data)


class AdCampaignUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdCampaign
        fields = [
            'name', 'status', 'daily_budget', 'lifetime_budget', 
            'start_date', 'end_date'
        ]


class AdGroupSerializer(serializers.ModelSerializer):
    campaign = AdCampaignSerializer(read_only=True)
    
    class Meta:
        model = AdGroup
        fields = [
            'id', 'campaign', 'platform_ad_group_id', 'name', 'status', 
            'targeting_data', 'created_at', 'updated_at', 'last_sync_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'last_sync_at']


class AdGroupCreateSerializer(serializers.ModelSerializer):
    campaign_id = serializers.UUIDField(write_only=True)
    
    class Meta:
        model = AdGroup
        fields = [
            'campaign_id', 'name', 'targeting_data'
        ]
    
    def validate_campaign_id(self, value):
        try:
            campaign = AdCampaign.objects.get(
                id=value,
                ad_account__user=self.context['request'].user
            )
            return value
        except AdCampaign.DoesNotExist:
            raise serializers.ValidationError("Campaign not found or access denied")
    
    def create(self, validated_data):
        campaign_id = validated_data.pop('campaign_id')
        campaign = AdCampaign.objects.get(id=campaign_id)
        validated_data['campaign'] = campaign
        return super().create(validated_data)


class AdSerializer(serializers.ModelSerializer):
    ad_group = AdGroupSerializer(read_only=True)
    
    class Meta:
        model = Ad
        fields = [
            'id', 'ad_group', 'platform_ad_id', 'name', 'status', 'ad_type',
            'headline', 'description', 'primary_text', 'call_to_action',
            'image_url', 'video_url', 'landing_page_url', 'created_at', 
            'updated_at', 'last_sync_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'last_sync_at']


class AdCreateSerializer(serializers.ModelSerializer):
    ad_group_id = serializers.UUIDField(write_only=True)
    
    class Meta:
        model = Ad
        fields = [
            'ad_group_id', 'name', 'ad_type', 'headline', 'description',
            'primary_text', 'call_to_action', 'image_url', 'video_url', 
            'landing_page_url'
        ]
    
    def validate_ad_group_id(self, value):
        try:
            ad_group = AdGroup.objects.get(
                id=value,
                campaign__ad_account__user=self.context['request'].user
            )
            return value
        except AdGroup.DoesNotExist:
            raise serializers.ValidationError("Ad group not found or access denied")
    
    def create(self, validated_data):
        ad_group_id = validated_data.pop('ad_group_id')
        ad_group = AdGroup.objects.get(id=ad_group_id)
        validated_data['ad_group'] = ad_group
        return super().create(validated_data)


class AdUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ad
        fields = [
            'name', 'status', 'headline', 'description', 'primary_text',
            'call_to_action', 'image_url', 'video_url', 'landing_page_url'
        ]


class AdMetricsSerializer(serializers.ModelSerializer):
    ad = AdSerializer(read_only=True)
    
    class Meta:
        model = AdMetrics
        fields = [
            'id', 'ad', 'date', 'impressions', 'clicks', 'spend', 'ctr', 'cpc', 'cpm',
            'conversions', 'conversion_rate', 'cost_per_conversion', 'likes', 'shares',
            'comments', 'platform_metrics', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class AdMetricsCreateSerializer(serializers.ModelSerializer):
    ad_id = serializers.UUIDField(write_only=True)
    
    class Meta:
        model = AdMetrics
        fields = [
            'ad_id', 'date', 'impressions', 'clicks', 'spend', 'ctr', 'cpc', 'cpm',
            'conversions', 'conversion_rate', 'cost_per_conversion', 'likes', 'shares',
            'comments', 'platform_metrics'
        ]
    
    def validate_ad_id(self, value):
        try:
            ad = Ad.objects.get(
                id=value,
                ad_group__campaign__ad_account__user=self.context['request'].user
            )
            return value
        except Ad.DoesNotExist:
            raise serializers.ValidationError("Ad not found or access denied")
    
    def create(self, validated_data):
        ad_id = validated_data.pop('ad_id')
        ad = Ad.objects.get(id=ad_id)
        validated_data['ad'] = ad
        return super().create(validated_data)


class AdServiceLogSerializer(serializers.ModelSerializer):
    ad_account = AdAccountSerializer(read_only=True)
    
    class Meta:
        model = AdServiceLog
        fields = [
            'id', 'ad_account', 'operation', 'status', 'response_time',
            'items_processed', 'items_failed', 'error_message', 'started_at', 'completed_at'
        ]
        read_only_fields = ['id', 'started_at', 'completed_at']


class CampaignInsightsSerializer(serializers.Serializer):
    """Serializer for campaign insights/analytics"""
    campaign_id = serializers.UUIDField()
    start_date = serializers.DateField()
    end_date = serializers.DateField()
    metrics = serializers.ListField(
        child=serializers.CharField(),
        required=False
    )
    
    def validate(self, data):
        if data['start_date'] > data['end_date']:
            raise serializers.ValidationError("Start date must be before end date")
        return data


class AdPerformanceSerializer(serializers.Serializer):
    """Serializer for ad performance data"""
    ad_id = serializers.UUIDField()
    date_range = serializers.ChoiceField(choices=[
        ('today', 'Today'),
        ('yesterday', 'Yesterday'),
        ('last_7_days', 'Last 7 Days'),
        ('last_30_days', 'Last 30 Days'),
        ('this_month', 'This Month'),
        ('last_month', 'Last Month'),
        ('custom', 'Custom Range')
    ])
    custom_start_date = serializers.DateField(required=False)
    custom_end_date = serializers.DateField(required=False)
    
    def validate(self, data):
        if data['date_range'] == 'custom':
            if not data.get('custom_start_date') or not data.get('custom_end_date'):
                raise serializers.ValidationError("Custom start and end dates are required for custom range")
            if data['custom_start_date'] > data['custom_end_date']:
                raise serializers.ValidationError("Custom start date must be before end date")
        return data 