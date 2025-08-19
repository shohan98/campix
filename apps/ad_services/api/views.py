from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db.models import Sum, Avg, Count
from ..models import AdCampaign, AdGroup, Ad, AdMetrics, AdServiceLog
from .serializers import (
    AdCampaignSerializer, AdCampaignCreateSerializer, AdCampaignUpdateSerializer,
    AdGroupSerializer, AdGroupCreateSerializer, AdSerializer, AdCreateSerializer,
    AdUpdateSerializer, AdMetricsSerializer, AdMetricsCreateSerializer,
    AdServiceLogSerializer, CampaignInsightsSerializer, AdPerformanceSerializer
)


class AdCampaignViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing ad campaigns
    """
    serializer_class = AdCampaignSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return AdCampaign.objects.filter(
            ad_account__user=self.request.user
        ).select_related('ad_account', 'ad_account__platform')
    
    def get_serializer_class(self):
        if self.action == 'create':
            return AdCampaignCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return AdCampaignUpdateSerializer
        return AdCampaignSerializer
    
    @action(detail=True, methods=['post'])
    def pause(self, request, pk=None):
        """Pause a campaign"""
        campaign = self.get_object()
        campaign.status = 'paused'
        campaign.save()
        
        return Response({
            'status': 'success',
            'message': 'Campaign paused successfully'
        })
    
    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """Activate a campaign"""
        campaign = self.get_object()
        campaign.status = 'active'
        campaign.save()
        
        return Response({
            'status': 'success',
            'message': 'Campaign activated successfully'
        })
    
    @action(detail=True, methods=['get'])
    def performance(self, request, pk=None):
        """Get campaign performance metrics"""
        campaign = self.get_object()
        
        # Get metrics for all ads in this campaign
        metrics = AdMetrics.objects.filter(
            ad__ad_group__campaign=campaign
        ).aggregate(
            total_impressions=Sum('impressions'),
            total_clicks=Sum('clicks'),
            total_spend=Sum('spend'),
            total_conversions=Sum('conversions')
        )
        
        # Calculate derived metrics
        if metrics['total_impressions'] and metrics['total_impressions'] > 0:
            ctr = (metrics['total_clicks'] / metrics['total_impressions']) * 100
            cpm = (metrics['total_spend'] / metrics['total_impressions']) * 1000
        else:
            ctr = 0
            cpm = 0
        
        if metrics['total_clicks'] and metrics['total_clicks'] > 0:
            cpc = metrics['total_spend'] / metrics['total_clicks']
        else:
            cpc = 0
        
        performance_data = {
            'campaign_id': campaign.id,
            'campaign_name': campaign.name,
            'metrics': {
                'impressions': metrics['total_impressions'] or 0,
                'clicks': metrics['total_clicks'] or 0,
                'spend': float(metrics['total_spend'] or 0),
                'conversions': metrics['total_conversions'] or 0,
                'ctr': round(ctr, 2),
                'cpc': round(float(cpc), 2),
                'cpm': round(float(cpm), 2)
            }
        }
        
        return Response(performance_data)
    
    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Get summary of all campaigns"""
        campaigns = self.get_queryset()
        
        summary = {
            'total_campaigns': campaigns.count(),
            'active_campaigns': campaigns.filter(status='active').count(),
            'paused_campaigns': campaigns.filter(status='paused').count(),
            'total_spend': float(campaigns.aggregate(
                total_spend=Sum('ad_groups__ads__metrics__spend')
            )['total_spend'] or 0),
            'platforms': {}
        }
        
        # Group by platform
        for campaign in campaigns:
            platform_name = campaign.ad_account.platform.name
            if platform_name not in summary['platforms']:
                summary['platforms'][platform_name] = {
                    'total': 0,
                    'active': 0,
                    'paused': 0
                }
            
            summary['platforms'][platform_name]['total'] += 1
            if campaign.status == 'active':
                summary['platforms'][platform_name]['active'] += 1
            elif campaign.status == 'paused':
                summary['platforms'][platform_name]['paused'] += 1
        
        return Response(summary)


class AdGroupViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing ad groups
    """
    serializer_class = AdGroupSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return AdGroup.objects.filter(
            campaign__ad_account__user=self.request.user
        ).select_related('campaign', 'campaign__ad_account')
    
    def get_serializer_class(self):
        if self.action == 'create':
            return AdGroupCreateSerializer
        return AdGroupSerializer
    
    @action(detail=True, methods=['get'])
    def ads(self, request, pk=None):
        """Get all ads in an ad group"""
        ad_group = self.get_object()
        ads = Ad.objects.filter(ad_group=ad_group)
        serializer = AdSerializer(ads, many=True)
        return Response(serializer.data)


class AdViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing ads
    """
    serializer_class = AdSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Ad.objects.filter(
            ad_group__campaign__ad_account__user=self.request.user
        ).select_related('ad_group', 'ad_group__campaign')
    
    def get_serializer_class(self):
        if self.action == 'create':
            return AdCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return AdUpdateSerializer
        return AdSerializer
    
    @action(detail=True, methods=['post'])
    def pause(self, request, pk=None):
        """Pause an ad"""
        ad = self.get_object()
        ad.status = 'paused'
        ad.save()
        
        return Response({
            'status': 'success',
            'message': 'Ad paused successfully'
        })
    
    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """Activate an ad"""
        ad = self.get_object()
        ad.status = 'active'
        ad.save()
        
        return Response({
            'status': 'success',
            'message': 'Ad activated successfully'
        })
    
    @action(detail=True, methods=['get'])
    def metrics(self, request, pk=None):
        """Get ad metrics"""
        ad = self.get_object()
        metrics = AdMetrics.objects.filter(ad=ad).order_by('-date')
        serializer = AdMetricsSerializer(metrics, many=True)
        return Response(serializer.data)


class AdMetricsViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing ad metrics
    """
    serializer_class = AdMetricsSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return AdMetrics.objects.filter(
            ad__ad_group__campaign__ad_account__user=self.request.user
        ).select_related('ad', 'ad__ad_group', 'ad__ad_group__campaign')
    
    def get_serializer_class(self):
        if self.action == 'create':
            return AdMetricsCreateSerializer
        return AdMetricsSerializer


class AdServiceLogViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for ad service logs (read-only)
    """
    serializer_class = AdServiceLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return AdServiceLog.objects.filter(
            ad_account__user=self.request.user
        ).select_related('ad_account')
    
    @action(detail=False, methods=['get'])
    def recent(self, request):
        """Get recent service logs"""
        recent_logs = self.get_queryset().order_by('-started_at')[:20]
        serializer = self.get_serializer(recent_logs, many=True)
        return Response(serializer.data)


class CampaignInsightsViewSet(viewsets.ViewSet):
    """
    ViewSet for campaign insights and analytics
    """
    permission_classes = [permissions.IsAuthenticated]
    
    @action(detail=False, methods=['post'])
    def get_insights(self, request):
        """Get campaign insights"""
        serializer = CampaignInsightsSerializer(data=request.data)
        if serializer.is_valid():
            campaign_id = serializer.validated_data['campaign_id']
            start_date = serializer.validated_data['start_date']
            end_date = serializer.validated_data['end_date']
            
            try:
                campaign = AdCampaign.objects.get(
                    id=campaign_id,
                    ad_account__user=request.user
                )
                
                # Get metrics for the date range
                metrics = AdMetrics.objects.filter(
                    ad__ad_group__campaign=campaign,
                    date__range=[start_date, end_date]
                ).aggregate(
                    total_impressions=Sum('impressions'),
                    total_clicks=Sum('clicks'),
                    total_spend=Sum('spend'),
                    total_conversions=Sum('conversions')
                )
                
                insights = {
                    'campaign_id': campaign.id,
                    'campaign_name': campaign.name,
                    'date_range': {
                        'start': start_date,
                        'end': end_date
                    },
                    'metrics': metrics
                }
                
                return Response(insights)
                
            except AdCampaign.DoesNotExist:
                return Response({
                    'error': 'Campaign not found or access denied'
                }, status=status.HTTP_404_NOT_FOUND)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AdPerformanceViewSet(viewsets.ViewSet):
    """
    ViewSet for ad performance analytics
    """
    permission_classes = [permissions.IsAuthenticated]
    
    @action(detail=False, methods=['post'])
    def get_performance(self, request):
        """Get ad performance data"""
        serializer = AdPerformanceSerializer(data=request.data)
        if serializer.is_valid():
            ad_id = serializer.validated_data['ad_id']
            date_range = serializer.validated_data['date_range']
            
            try:
                ad = Ad.objects.get(
                    id=ad_id,
                    ad_group__campaign__ad_account__user=request.user
                )
                
                # Calculate date range
                from datetime import date, timedelta
                today = date.today()
                
                if date_range == 'today':
                    start_date = today
                    end_date = today
                elif date_range == 'yesterday':
                    start_date = today - timedelta(days=1)
                    end_date = start_date
                elif date_range == 'last_7_days':
                    start_date = today - timedelta(days=7)
                    end_date = today
                elif date_range == 'last_30_days':
                    start_date = today - timedelta(days=30)
                    end_date = today
                elif date_range == 'this_month':
                    start_date = today.replace(day=1)
                    end_date = today
                elif date_range == 'last_month':
                    if today.month == 1:
                        start_date = today.replace(year=today.year-1, month=12, day=1)
                    else:
                        start_date = today.replace(month=today.month-1, day=1)
                    end_date = start_date.replace(day=28) + timedelta(days=4)
                    end_date = end_date.replace(day=1) - timedelta(days=1)
                elif date_range == 'custom':
                    start_date = serializer.validated_data['custom_start_date']
                    end_date = serializer.validated_data['custom_end_date']
                
                # Get metrics for the date range
                metrics = AdMetrics.objects.filter(
                    ad=ad,
                    date__range=[start_date, end_date]
                ).order_by('date')
                
                performance_data = {
                    'ad_id': ad.id,
                    'ad_name': ad.name,
                    'date_range': {
                        'start': start_date,
                        'end': end_date
                    },
                    'daily_metrics': AdMetricsSerializer(metrics, many=True).data,
                    'summary': metrics.aggregate(
                        total_impressions=Sum('impressions'),
                        total_clicks=Sum('clicks'),
                        total_spend=Sum('spend'),
                        total_conversions=Sum('conversions')
                    )
                }
                
                return Response(performance_data)
                
            except Ad.DoesNotExist:
                return Response({
                    'error': 'Ad not found or access denied'
                }, status=status.HTTP_404_NOT_FOUND)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST) 