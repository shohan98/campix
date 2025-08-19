from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api.views import (
    AdCampaignViewSet, AdGroupViewSet, AdViewSet, AdMetricsViewSet,
    AdServiceLogViewSet, CampaignInsightsViewSet, AdPerformanceViewSet
)

router = DefaultRouter()
router.register(r'campaigns', AdCampaignViewSet, basename='ad-campaign')
router.register(r'ad-groups', AdGroupViewSet, basename='ad-group')
router.register(r'ads', AdViewSet, basename='ad')
router.register(r'metrics', AdMetricsViewSet, basename='ad-metrics')
router.register(r'service-logs', AdServiceLogViewSet, basename='ad-service-log')
router.register(r'insights', CampaignInsightsViewSet, basename='campaign-insights')
router.register(r'performance', AdPerformanceViewSet, basename='ad-performance')

app_name = 'ad_services'

urlpatterns = [
    path('api/', include(router.urls)),
] 