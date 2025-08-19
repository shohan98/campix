from django.contrib import admin
from django.utils.html import format_html
from .models import AdCampaign, AdGroup, Ad, AdMetrics, AdServiceLog


@admin.register(AdCampaign)
class AdCampaignAdmin(admin.ModelAdmin):
    list_display = ['campaign_name', 'user', 'platform', 'status', 'campaign_type', 'budget', 'start_date', 'created_at']
    list_filter = ['status', 'campaign_type', 'platform', 'created_at', 'start_date']
    search_fields = ['campaign_name', 'user__email', 'platform_campaign_id']
    readonly_fields = ['id', 'created_at', 'updated_at']
    list_select_related = ['user']
    
    fieldsets = (
        ('Campaign Information', {
            'fields': ('user', 'platform_campaign_id', 'platform', 'campaign_name', 'campaign_type', 'status')
        }),
        ('Budget & Targeting', {
            'fields': ('budget', 'daily_budget', 'target_audience', 'geographic_targeting')
        }),
        ('Performance Metrics', {
            'fields': ('impressions', 'clicks', 'conversions', 'spend'),
            'classes': ('collapse',)
        }),
        ('Timing', {
            'fields': ('start_date', 'end_date')
        }),
        ('System Information', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')


@admin.register(AdGroup)
class AdGroupAdmin(admin.ModelAdmin):
    list_display = ['ad_group_name', 'campaign', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['ad_group_name', 'campaign__campaign_name', 'platform_ad_group_id']
    readonly_fields = ['id', 'created_at', 'updated_at']
    list_select_related = ['campaign']
    
    fieldsets = (
        ('Ad Group Information', {
            'fields': ('campaign', 'platform_ad_group_id', 'ad_group_name', 'status')
        }),
        ('Targeting & Bidding', {
            'fields': ('targeting_criteria', 'bid_amount')
        }),
        ('Performance Metrics', {
            'fields': ('impressions', 'clicks', 'conversions', 'spend'),
            'classes': ('collapse',)
        }),
        ('System Information', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Ad)
class AdAdmin(admin.ModelAdmin):
    list_display = ['ad_name', 'ad_group', 'status', 'ad_type', 'headline', 'created_at']
    list_filter = ['status', 'ad_type', 'created_at']
    search_fields = ['ad_name', 'ad_group__ad_group_name', 'platform_ad_id', 'headline']
    readonly_fields = ['id', 'created_at', 'updated_at']
    list_select_related = ['ad_group']
    
    fieldsets = (
        ('Ad Information', {
            'fields': ('ad_group', 'platform_ad_id', 'ad_name', 'status', 'ad_type')
        }),
        ('Content', {
            'fields': ('headline', 'description', 'display_url', 'final_url')
        }),
        ('Media Assets', {
            'fields': ('image_url', 'video_url', 'thumbnail_url')
        }),
        ('Performance Metrics', {
            'fields': ('impressions', 'clicks', 'conversions', 'spend', 'ctr', 'cpc'),
            'classes': ('collapse',)
        }),
        ('Quality Metrics', {
            'fields': ('quality_score', 'relevance_score'),
            'classes': ('collapse',)
        }),
        ('System Information', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(AdMetrics)
class AdMetricsAdmin(admin.ModelAdmin):
    list_display = ['ad', 'date', 'impressions', 'clicks', 'spend', 'ctr', 'cpc', 'conversions']
    list_filter = ['date', 'created_at']
    search_fields = ['ad__ad_name', 'ad__ad_group__ad_group_name']
    readonly_fields = ['id', 'created_at', 'updated_at', 'reach', 'frequency']
    list_select_related = ['ad', 'ad__ad_group', 'ad__ad_group__campaign']
    
    fieldsets = (
        ('Metrics Information', {
            'fields': ('ad', 'date')
        }),
        ('Basic Metrics', {
            'fields': ('impressions', 'clicks', 'spend')
        }),
        ('Calculated Metrics', {
            'fields': ('ctr', 'cpc', 'cpm')
        }),
        ('Conversion Metrics', {
            'fields': ('conversions', 'conversion_rate', 'cost_per_conversion')
        }),
        ('Quality Metrics', {
            'fields': ('quality_score', 'relevance_score'),
            'classes': ('collapse',)
        }),
        ('Additional Metrics', {
            'fields': ('reach', 'frequency', 'video_views', 'video_view_rate'),
            'classes': ('collapse',)
        }),
        ('System Information', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('ad', 'ad__ad_group', 'ad__ad_group__campaign')


@admin.register(AdServiceLog)
class AdServiceLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'operation_type', 'platform', 'status', 'target_object', 'records_processed', 'created_at']
    list_filter = ['operation_type', 'platform', 'status', 'created_at']
    search_fields = ['user__email', 'operation_type', 'platform', 'target_object']
    readonly_fields = ['id', 'created_at', 'updated_at']
    list_select_related = ['user']
    
    fieldsets = (
        ('Service Information', {
            'fields': ('user', 'operation_type', 'platform', 'status')
        }),
        ('Operation Details', {
            'fields': ('target_object', 'target_id', 'operation_data')
        }),
        ('Results', {
            'fields': ('records_processed', 'records_created', 'records_updated', 'records_failed')
        }),
        ('Error Handling', {
            'fields': ('error_message', 'error_details'),
            'classes': ('collapse',)
        }),
        ('Performance', {
            'fields': ('execution_time',),
            'classes': ('collapse',)
        }),
        ('System Information', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    ) 