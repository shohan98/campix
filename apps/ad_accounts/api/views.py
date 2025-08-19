from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.utils import timezone
from apps.core.utils import APIResponse, ResponseMixin
from ..models import AdPlatform, AdAccount, AdAccountPermission, AdAccountSyncLog
from .serializers import (
    AdPlatformSerializer, AdAccountSerializer, AdAccountCreateSerializer,
    AdAccountUpdateSerializer, AdAccountSyncLogSerializer, AdAccountConnectionSerializer,
    AdAccountOAuthCallbackSerializer, AdAccountTestConnectionSerializer
)


class AdPlatformViewSet(viewsets.ReadOnlyModelViewSet, ResponseMixin):
    """
    ViewSet for ad platforms (read-only)
    """
    queryset = AdPlatform.objects.filter(is_active=True)
    serializer_class = AdPlatformSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    @action(detail=True, methods=['get'])
    def accounts(self, request, pk=None):
        """Get all accounts for a specific platform"""
        platform = self.get_object()
        accounts = AdAccount.objects.filter(
            user=request.user,
            platform=platform
        )
        serializer = AdAccountSerializer(accounts, many=True)
        return self.success_response(
            data=serializer.data,
            message=f"Accounts retrieved for {platform.display_name}"
        )


class AdAccountViewSet(viewsets.ModelViewSet, ResponseMixin):
    """
    ViewSet for managing user's ad accounts
    """
    serializer_class = AdAccountSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return AdAccount.objects.filter(user=self.request.user)
    
    def get_serializer_class(self):
        if self.action == 'create':
            return AdAccountCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return AdAccountUpdateSerializer
        return AdAccountSerializer
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            self.perform_create(serializer)
            return self.created(
                data=serializer.data,
                message="Ad account created successfully"
            )
        return self.validation_error_response(serializer.errors)
    
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        if serializer.is_valid():
            serializer.save()
            return self.updated(
                data=serializer.data,
                message="Ad account updated successfully"
            )
        return self.validation_error_response(serializer.errors)
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return self.deleted(message="Ad account deleted successfully")
    
    @action(detail=True, methods=['post'])
    def test_connection(self, request, pk=None):
        """Test the connection to the ad platform"""
        ad_account = self.get_object()
        
        try:
            # Here you would implement the actual connection test
            # For now, we'll just update the status
            ad_account.status = 'active'
            ad_account.last_sync_at = timezone.now()
            ad_account.error_message = ''
            ad_account.save()
            
            return self.success_response(
                data={
                    'account_status': ad_account.status,
                    'last_sync_at': ad_account.last_sync_at
                },
                message="Connection test successful"
            )
        except Exception as e:
            ad_account.status = 'error'
            ad_account.error_message = str(e)
            ad_account.save()
            
            return self.error_response(
                message=f"Connection test failed: {str(e)}",
                status_code=status.HTTP_400_BAD_REQUEST,
                error_code="CONNECTION_TEST_FAILED"
            )
    
    @action(detail=True, methods=['post'])
    def sync(self, request, pk=None):
        """Sync data from the ad platform"""
        ad_account = self.get_object()
        sync_type = request.data.get('sync_type', 'general')
        
        # Create sync log entry
        sync_log = AdAccountSyncLog.objects.create(
            ad_account=ad_account,
            sync_type=sync_type,
            status='in_progress'
        )
        
        try:
            # Here you would implement the actual sync logic
            # For now, we'll just simulate a successful sync
            sync_log.status = 'success'
            sync_log.items_synced = 10
            sync_log.completed_at = timezone.now()
            sync_log.save()
            
            # Update account last sync time
            ad_account.last_sync_at = timezone.now()
            ad_account.save()
            
            return self.success_response(
                data={
                    'sync_log_id': sync_log.id,
                    'items_synced': sync_log.items_synced,
                    'completed_at': sync_log.completed_at
                },
                message="Sync completed successfully"
            )
        except Exception as e:
            sync_log.status = 'failed'
            sync_log.error_message = str(e)
            sync_log.completed_at = timezone.now()
            sync_log.save()
            
            return self.error_response(
                message=f"Sync failed: {str(e)}",
                status_code=status.HTTP_400_BAD_REQUEST,
                error_code="SYNC_FAILED"
            )
    
    @action(detail=False, methods=['post'])
    def connect_oauth(self, request):
        """Initiate OAuth connection flow"""
        serializer = AdAccountConnectionSerializer(data=request.data)
        if serializer.is_valid():
            platform_name = serializer.validated_data['platform']
            platform = AdPlatform.objects.get(name=platform_name)
            
            # Here you would implement the OAuth flow
            # For now, we'll return a mock authorization URL
            auth_url = f"https://{platform_name}.com/oauth/authorize?client_id=your_client_id&redirect_uri=your_redirect_uri"
            
            return self.success_response(
                data={
                    'authorization_url': auth_url,
                    'platform': platform_name
                },
                message="OAuth authorization URL generated"
            )
        
        return self.validation_error_response(serializer.errors)
    
    @action(detail=False, methods=['post'])
    def oauth_callback(self, request):
        """Handle OAuth callback"""
        serializer = AdAccountOAuthCallbackSerializer(data=request.data)
        if serializer.is_valid():
            platform_name = serializer.validated_data['platform']
            code = serializer.validated_data['code']
            
            try:
                # Here you would exchange the code for access tokens
                # For now, we'll create a mock account
                platform = AdPlatform.objects.get(name=platform_name)
                
                ad_account = AdAccount.objects.create(
                    user=request.user,
                    platform=platform,
                    account_name=f"{platform.display_name} Account",
                    access_token="mock_access_token",
                    refresh_token="mock_refresh_token",
                    status='pending_verification'
                )
                
                return self.created(
                    data={
                        'account_id': ad_account.id,
                        'account_name': ad_account.account_name,
                        'platform': platform_name
                    },
                    message="Account connected successfully"
                )
            except Exception as e:
                return self.error_response(
                    message=f"Failed to connect account: {str(e)}",
                    status_code=status.HTTP_400_BAD_REQUEST,
                    error_code="OAUTH_CONNECTION_FAILED"
                )
        
        return self.validation_error_response(serializer.errors)
    
    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Get summary of user's ad accounts"""
        accounts = self.get_queryset()
        
        summary = {
            'total_accounts': accounts.count(),
            'active_accounts': accounts.filter(status='active').count(),
            'platforms': {}
        }
        
        for platform in AdPlatform.objects.filter(is_active=True):
            platform_accounts = accounts.filter(platform=platform)
            summary['platforms'][platform.name] = {
                'total': platform_accounts.count(),
                'active': platform_accounts.filter(status='active').count(),
                'primary': platform_accounts.filter(is_primary=True).count()
            }
        
        return self.success_response(
            data=summary,
            message="Account summary retrieved successfully"
        )


class AdAccountPermissionViewSet(viewsets.ReadOnlyModelViewSet, ResponseMixin):
    """
    ViewSet for ad account permissions (read-only)
    """
    serializer_class = AdAccountPermissionSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return AdAccountPermission.objects.filter(
            ad_account__user=self.request.user
        )


class AdAccountSyncLogViewSet(viewsets.ReadOnlyModelViewSet, ResponseMixin):
    """
    ViewSet for ad account sync logs (read-only)
    """
    serializer_class = AdAccountSyncLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return AdAccountSyncLog.objects.filter(
            ad_account__user=self.request.user
        )
    
    @action(detail=False, methods=['get'])
    def recent(self, request):
        """Get recent sync logs"""
        recent_logs = self.get_queryset().order_by('-started_at')[:10]
        serializer = self.get_serializer(recent_logs, many=True)
        return self.success_response(
            data=serializer.data,
            message="Recent sync logs retrieved successfully"
        ) 