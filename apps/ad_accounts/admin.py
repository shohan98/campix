from django.contrib import admin
from django.utils.html import format_html
from .models import AdPlatform, AdAccount, AdAccountPermission, AdAccountSyncLog


@admin.register(AdPlatform)
class AdPlatformAdmin(admin.ModelAdmin):
    list_display = ['name', 'platform_type', 'is_active', 'created_at']
    list_filter = ['platform_type', 'is_active', 'created_at']
    search_fields = ['name']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'platform_type', 'api_endpoint', 'is_active')
        }),
        ('Features & Limits', {
            'fields': ('features', 'rate_limits'),
            'classes': ('collapse',)
        }),
        ('System Information', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(AdAccount)
class AdAccountAdmin(admin.ModelAdmin):
    list_display = ['user', 'platform', 'account_name', 'status', 'account_type', 'last_sync', 'created_at']
    list_filter = ['platform', 'status', 'account_type', 'created_at', 'last_sync']
    search_fields = ['user__email', 'account_name', 'account_id']
    readonly_fields = ['id', 'created_at', 'updated_at']
    list_select_related = ['user', 'platform']
    
    fieldsets = (
        ('Account Information', {
            'fields': ('user', 'platform', 'account_name', 'account_id', 'account_type', 'status')
        }),
        ('API Credentials', {
            'fields': ('api_key', 'api_secret', 'access_token', 'refresh_token', 'token_expires_at'),
            'classes': ('collapse',)
        }),
        ('Account Settings', {
            'fields': ('timezone', 'currency', 'language')
        }),
        ('Performance Metrics', {
            'fields': ('total_spend', 'total_impressions', 'total_clicks', 'total_conversions'),
            'classes': ('collapse',)
        }),
        ('Sync Settings', {
            'fields': ('auto_sync', 'sync_frequency', 'last_sync')
        }),
        ('System Information', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'platform')


@admin.register(AdAccountPermission)
class AdAccountPermissionAdmin(admin.ModelAdmin):
    list_display = ['user', 'ad_account', 'permission_level', 'is_active', 'granted_at', 'expires_at']
    list_filter = ['permission_level', 'is_active', 'granted_at']
    search_fields = ['user__email', 'ad_account__account_name']
    readonly_fields = ['id', 'granted_at']
    list_select_related = ['user', 'ad_account']
    
    fieldsets = (
        ('Permission Information', {
            'fields': ('user', 'ad_account', 'permission_level', 'is_active')
        }),
        ('Grant Information', {
            'fields': ('granted_by', 'granted_at', 'expires_at')
        }),
        ('System Information', {
            'fields': ('id',),
            'classes': ('collapse',)
        }),
    )


@admin.register(AdAccountSyncLog)
class AdAccountSyncLogAdmin(admin.ModelAdmin):
    list_display = ['ad_account', 'sync_type', 'status', 'records_processed', 'records_failed', 'start_time', 'end_time']
    list_filter = ['sync_type', 'status', 'start_time']
    search_fields = ['ad_account__account_name', 'sync_type', 'error_message']
    readonly_fields = ['id', 'start_time', 'end_time', 'duration']
    list_select_related = ['ad_account']
    
    fieldsets = (
        ('Sync Information', {
            'fields': ('ad_account', 'sync_type', 'status')
        }),
        ('Results', {
            'fields': ('records_processed', 'records_created', 'records_updated', 'records_failed')
        }),
        ('Timing', {
            'fields': ('start_time', 'end_time', 'duration')
        }),
        ('Error Details', {
            'fields': ('error_message', 'error_details'),
            'classes': ('collapse',)
        }),
        ('System Information', {
            'fields': ('id',),
            'classes': ('collapse',)
        }),
    )
    
    def duration(self, obj):
        if obj.duration:
            return f"{obj.duration.total_seconds():.2f}s"
        return "-"
    duration.short_description = "Duration" 