from django.urls import path
from .views import (
    CountryCodesView,
    UserRegistrationView,
    EmailVerificationView,
    PhoneVerificationView,
    ResendVerificationView,
    EmailLoginView,
    GoogleLoginView,
    FacebookLoginView,
    UserProfileView,
    user_status,
    ForgotPasswordView,
    ResetPasswordView,
    ChangePasswordView,
    UserSessionsView,
    LogoutSessionView,
    LogoutAllSessionsView
)

app_name = 'accounts_api'

urlpatterns = [
    # Country codes
    path('country-codes/', CountryCodesView.as_view(), name='country_codes'),
    
    # User registration and verification
    path('register/', UserRegistrationView.as_view(), name='user_register'),
    path('verify-email/', EmailVerificationView.as_view(), name='verify_email'),
    path('verify-phone/', PhoneVerificationView.as_view(), name='verify_phone'),
    path('resend-verification/', ResendVerificationView.as_view(), name='resend_verification'),
    
    # User login
    path('login/', EmailLoginView.as_view(), name='email_login'),
    path('google-login/', GoogleLoginView.as_view(), name='google_login'),
    path('facebook-login/', FacebookLoginView.as_view(), name='facebook_login'),
    
    # User profile and status
    path('profile/', UserProfileView.as_view(), name='user_profile'),
    path('status/', user_status, name='user_status'),
    
    # Password reset
    path('forgot-password/', ForgotPasswordView.as_view(), name='forgot_password'),
    path('reset-password/', ResetPasswordView.as_view(), name='reset_password'),
    path('change-password/', ChangePasswordView.as_view(), name='change_password'),
    
    # Session management
    path('sessions/', UserSessionsView.as_view(), name='user_sessions'),
    path('sessions/logout/', LogoutSessionView.as_view(), name='logout_session'),
    path('sessions/logout-all/', LogoutAllSessionsView.as_view(), name='logout_all_sessions'),
] 