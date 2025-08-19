from django.urls import path, include
from rest_framework_simplejwt.views import (
    TokenRefreshView,
    TokenVerifyView,
    TokenBlacklistView,
)

app_name = 'accounts'

urlpatterns = [
    # JWT Token endpoints
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('token/verify/', TokenVerifyView.as_view(), name='token_verify'),
    path('token/blacklist/', TokenBlacklistView.as_view(), name='token_blacklist'),
    
    # API endpoints
    path('', include('apps.accounts.api.urls')),
    
    # Note: Other endpoints will be added when their corresponding views are implemented
    # For now, all functionality is available through the API endpoints
] 