"""
URL configuration for campix project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

# API Schema
schema_view = get_schema_view(
    openapi.Info(
        title="Campix AI API",
        default_version='v1',
        description="Comprehensive API for Campix AI - User Portal and Campaign Management",
        terms_of_service="https://www.campix.ai/terms/",
        contact=openapi.Contact(email="contact@campix.ai"),
        license=openapi.License(name="MIT License"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    # Django Admin
    path('admin/', admin.site.urls),
    
    # API Documentation
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    path('swagger.json', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    path('swagger.yaml', schema_view.without_ui(cache_timeout=0), name='schema-yaml'),
    
    # API Endpoints
    path('api/v1/', include([
        # Authentication & Accounts
        path('auth/', include('apps.accounts.urls')),
        
        # Core functionality
        path('core/', include('apps.core.urls')),
        
        # Campaigns
        path('campaigns/', include('apps.campaigns.urls')),
        
        # Analytics
        path('analytics/', include('apps.analytics.urls')),
        
        # Notifications
        path('notifications/', include('apps.notifications.urls')),
        
        # AI Automation
        path('automation/', include('apps.automation.urls')),
    ])),
]

# Serve static and media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Custom admin site configuration
admin.site.site_header = "Campix AI Administration"
admin.site.site_title = "Campix AI Admin Portal"
admin.site.index_title = "Welcome to Campix AI Administration"
