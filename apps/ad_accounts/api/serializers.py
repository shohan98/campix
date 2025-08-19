from rest_framework import serializers
from ..models import AdPlatform, AdAccount, AdAccountPermission, AdAccountSyncLog


class AdPlatformSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdPlatform
        fields = ['id', 'name', 'display_name', 'description', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']


class AdAccountPermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdAccountPermission
        fields = ['id', 'permission_type', 'scope', 'is_active', 'granted_at', 'expires_at']
        read_only_fields = ['id', 'granted_at']


class AdAccountSerializer(serializers.ModelSerializer):
    platform = AdPlatformSerializer(read_only=True)
    permissions = AdAccountPermissionSerializer(many=True, read_only=True)
    
    class Meta:
        model = AdAccount
        fields = [
            'id', 'platform', 'account_name', 'account_id', 'status', 
            'is_primary', 'last_sync_at', 'created_at', 'updated_at', 
            'expires_at', 'permissions'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'last_sync_at']


class AdAccountCreateSerializer(serializers.ModelSerializer):
    platform_name = serializers.CharField(write_only=True)
    
    class Meta:
        model = AdAccount
        fields = [
            'platform_name', 'account_name', 'account_id', 'access_token', 
            'refresh_token', 'client_id', 'client_secret', 'is_primary'
        ]
    
    def create(self, validated_data):
        platform_name = validated_data.pop('platform_name')
        try:
            platform = AdPlatform.objects.get(name=platform_name, is_active=True)
        except AdPlatform.DoesNotExist:
            raise serializers.ValidationError(f"Platform '{platform_name}' not found or inactive")
        
        validated_data['platform'] = platform
        validated_data['user'] = self.context['request'].user
        
        return super().create(validated_data)


class AdAccountUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdAccount
        fields = [
            'account_name', 'access_token', 'refresh_token', 
            'client_id', 'client_secret', 'is_primary'
        ]
    
    def update(self, instance, validated_data):
        # If making this account primary, unset other primary accounts
        if validated_data.get('is_primary', False):
            AdAccount.objects.filter(
                user=instance.user,
                platform=instance.platform,
                is_primary=True
            ).exclude(id=instance.id).update(is_primary=False)
        
        return super().update(instance, validated_data)


class AdAccountSyncLogSerializer(serializers.ModelSerializer):
    ad_account = AdAccountSerializer(read_only=True)
    
    class Meta:
        model = AdAccountSyncLog
        fields = [
            'id', 'ad_account', 'sync_type', 'status', 'items_synced', 
            'items_failed', 'error_message', 'started_at', 'completed_at'
        ]
        read_only_fields = ['id', 'started_at', 'completed_at']


class AdAccountConnectionSerializer(serializers.Serializer):
    """Serializer for OAuth connection flow"""
    platform = serializers.ChoiceField(choices=AdPlatform.PLATFORM_CHOICES)
    redirect_uri = serializers.URLField(required=False)
    
    def validate_platform(self, value):
        try:
            platform = AdPlatform.objects.get(name=value, is_active=True)
            return value
        except AdPlatform.DoesNotExist:
            raise serializers.ValidationError(f"Platform '{value}' not found or inactive")


class AdAccountOAuthCallbackSerializer(serializers.Serializer):
    """Serializer for OAuth callback data"""
    platform = serializers.ChoiceField(choices=AdPlatform.PLATFORM_CHOICES)
    code = serializers.CharField()
    state = serializers.CharField(required=False)
    
    def validate_platform(self, value):
        try:
            platform = AdPlatform.objects.get(name=value, is_active=True)
            return value
        except AdPlatform.DoesNotExist:
            raise serializers.ValidationError(f"Platform '{value}' not found or inactive")


class AdAccountTestConnectionSerializer(serializers.Serializer):
    """Serializer for testing account connection"""
    ad_account_id = serializers.UUIDField()
    
    def validate_ad_account_id(self, value):
        try:
            ad_account = AdAccount.objects.get(id=value, user=self.context['request'].user)
            return value
        except AdAccount.DoesNotExist:
            raise serializers.ValidationError("Ad account not found or access denied") 