from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api.views import (
    AdPlatformViewSet, AdAccountViewSet, AdAccountPermissionViewSet,
    AdAccountSyncLogViewSet
)

router = DefaultRouter()
router.register(r'platforms', AdPlatformViewSet, basename='ad-platform')
router.register(r'accounts', AdAccountViewSet, basename='ad-account')
router.register(r'permissions', AdAccountPermissionViewSet, basename='ad-account-permission')
router.register(r'sync-logs', AdAccountSyncLogViewSet, basename='ad-account-sync-log')

app_name = 'ad_accounts'

urlpatterns = [
    path('api/', include(router.urls)),
] 