from django.conf import settings
from django.utils import timezone
from .models import PhoneVerification
import random
import string


def send_phone_verification(user, country_code, phone_number):
    """
    Send phone verification code to user
    """
    # Generate verification code
    verification_code = ''.join(random.choices(string.digits, k=6))
    
    # Create or update verification record
    from .models import PhoneVerification
    verification, created = PhoneVerification.objects.get_or_create(
        user=user,
        phone_number=phone_number,
        defaults={
            'code': verification_code,
            'expires_at': timezone.now() + timezone.timedelta(minutes=10)
        }
    )
    
    if not created:
        verification.code = verification_code
        verification.expires_at = timezone.now() + timezone.timedelta(minutes=10)
        verification.is_used = False
        verification.save()
    
    # Here you would integrate with your SMS service provider
    # For now, we'll just print the code
    print(f"SMS verification code for {user.email}: {verification_code}")
    
    return verification_code


def verify_phone_code(country_code, phone_number, code):
    """
    Verify phone verification code
    """
    from .models import PhoneVerification, User
    
    try:
        # Find user by phone number
        user = User.objects.get(country_code=country_code, phone_number=phone_number)
        
        # Find verification record
        verification = PhoneVerification.objects.get(
            user=user,
            phone_number=phone_number,
            code=code,
            is_used=False,
            expires_at__gt=timezone.now()
        )
        
        # Mark as used
        verification.is_used = True
        verification.save()
        
        # Activate user
        user.is_phone_verified = True
        user.is_active = True
        user.save()
        
        return user
        
    except (User.DoesNotExist, PhoneVerification.DoesNotExist):
        return None


def create_user_session(user, request, refresh_token=None, login_method='email'):
    """
    Create a new user session record
    """
    from .models import UserSession
    import user_agents
    
    # Get client information from request
    user_agent_string = request.META.get('HTTP_USER_AGENT', '')
    ip_address = get_client_ip(request)
    
    # Parse user agent
    user_agent = user_agents.parse(user_agent_string)
    
    # Get browser information
    browser = f"{user_agent.browser.family} {user_agent.browser.version_string}"
    device_type = 'mobile' if user_agent.is_mobile else 'tablet' if user_agent.is_tablet else 'desktop'
    
    # Get location information (you might want to integrate with a geolocation service)
    location_info = get_location_from_ip(ip_address)
    
    # Create session record
    session = UserSession.objects.create(
        user=user,
        session_key=request.session.session_key,
        refresh_token=refresh_token,
        browser=browser,
        device_type=device_type,
        user_agent=user_agent_string,
        ip_address=ip_address,
        location=location_info.get('location', ''),
        country=location_info.get('country', ''),
        city=location_info.get('city', ''),
        login_method=login_method,
        expires_at=timezone.now() + timezone.timedelta(days=30)  # 30 days expiry
    )
    
    return session


def get_client_ip(request):
    """
    Get client IP address from request
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def get_location_from_ip(ip_address):
    """
    Get location information from IP address
    This is a placeholder - you should integrate with a real geolocation service
    """
    # For now, return placeholder data
    # In production, you might use services like:
    # - ipapi.co
    # - ipstack.com
    # - maxmind.com
    
    # Placeholder data for demonstration
    location_data = {
        'location': 'Unknown Location',
        'country': 'Unknown',
        'city': 'Unknown'
    }
    
    # You can add basic IP-based location logic here
    # For example, if you have a local database or want to use a free service
    
    return location_data


def update_session_activity(session_key):
    """
    Update session activity timestamp
    """
    from .models import UserSession
    
    try:
        session = UserSession.objects.get(session_key=session_key, is_active=True)
        session.update_activity()
        return session
    except UserSession.DoesNotExist:
        return None


def cleanup_expired_sessions():
    """
    Clean up expired sessions
    """
    from .models import UserSession
    
    # Mark expired sessions as inactive
    expired_sessions = UserSession.objects.filter(
        is_active=True,
        expires_at__lt=timezone.now()
    )
    
    for session in expired_sessions:
        session.mark_inactive()
    
    return expired_sessions.count() 