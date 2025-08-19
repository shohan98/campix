from django.test import TestCase
from django.contrib.auth import get_user_model, authenticate
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from .models import EmailVerification, PhoneVerification
from .backends import VerifiedUserBackend
from django.utils import timezone

User = get_user_model()


class UserModelTest(TestCase):
    """Test User model functionality"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='testpass123'
        )
    
    def test_user_verification_property(self):
        """Test that is_verified property works correctly"""
        # Initially user should not be verified
        self.assertFalse(self.user.is_verified)
        
        # Verify email
        self.user.is_email_verified = True
        self.user.save()
        self.assertTrue(self.user.is_verified)
        
        # Unverify email and verify phone
        self.user.is_email_verified = False
        self.user.is_phone_verified = True
        self.user.save()
        self.assertTrue(self.user.is_verified)
        
        # Both unverified
        self.user.is_phone_verified = False
        self.user.save()
        self.assertFalse(self.user.is_verified)


class VerifiedUserBackendTest(TestCase):
    """Test custom authentication backend"""
    
    def setUp(self):
        self.backend = VerifiedUserBackend()
        self.user = User.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='testpass123',
            is_active=True
        )
    
    def test_unverified_user_cannot_authenticate(self):
        """Test that unverified users cannot authenticate"""
        user = self.backend.authenticate(
            request=None,
            email='test@example.com',
            password='testpass123'
        )
        self.assertIsNone(user)
    
    def test_verified_user_can_authenticate(self):
        """Test that verified users can authenticate"""
        self.user.is_email_verified = True
        self.user.save()
        
        user = self.backend.authenticate(
            request=None,
            email='test@example.com',
            password='testpass123'
        )
        self.assertEqual(user, self.user)


class AuthenticationAPITest(APITestCase):
    """Test authentication API endpoints"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='testpass123',
            is_active=True
        )
    
    def test_email_login_unverified_user(self):
        """Test that unverified users cannot login"""
        url = '/api/v1/auth/api/login/'
        data = {
            'email': 'test@example.com',
            'password': 'testpass123'
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn('Please verify your email or phone number', response.data['message'])
    
    def test_email_login_verified_user(self):
        """Test that verified users can login"""
        self.user.is_email_verified = True
        self.user.save()
        
        url = '/api/v1/auth/api/login/'
        data = {
            'email': 'test@example.com',
            'password': 'testpass123'
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('tokens', response.data['data'])
    
    def test_google_login_new_user(self):
        """Test Google OAuth login for new user"""
        url = '/api/v1/auth/api/google-login/'
        data = {
            'google_id': 'google123456',
            'email': 'google@example.com',
            'first_name': 'Google',
            'last_name': 'User'
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('tokens', response.data['data'])
        
        # Check that user was created with Google ID
        user = User.objects.get(email='google@example.com')
        self.assertEqual(user.google_id, 'google123456')
        self.assertTrue(user.is_email_verified)
    
    def test_facebook_login_new_user(self):
        """Test Facebook OAuth login for new user"""
        url = '/api/v1/auth/api/facebook-login/'
        data = {
            'facebook_id': 'fb123456',
            'email': 'facebook@example.com',
            'first_name': 'Facebook',
            'last_name': 'User'
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('tokens', response.data['data'])
        
        # Check that user was created with Facebook ID
        user = User.objects.get(email='facebook@example.com')
        self.assertEqual(user.facebook_id, 'fb123456')
        self.assertTrue(user.is_email_verified)


class VerificationAPITest(APITestCase):
    """Test verification API endpoints"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='testpass123',
            is_active=False
        )
    
    def test_email_verification(self):
        """Test email verification process"""
        # Create verification record
        verification = EmailVerification.objects.create(
            user=self.user,
            email='test@example.com',
            code='123456',
            expires_at=timezone.now() + timezone.timedelta(hours=24)
        )
        
        url = '/api/v1/auth/api/verify-email/'
        data = {
            'email': 'test@example.com',
            'code': '123456'
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Check that user is now verified and active
        self.user.refresh_from_db()
        self.assertTrue(self.user.is_email_verified)
        self.assertTrue(self.user.is_active)
    
    def test_phone_verification(self):
        """Test phone verification process"""
        # Set phone number for user
        self.user.country_code = '+1'
        self.user.phone_number = '1234567890'
        self.user.save()
        
        # Create verification record
        verification = PhoneVerification.objects.create(
            user=self.user,
            phone_number='1234567890',
            code='123456',
            expires_at=timezone.now() + timezone.timedelta(hours=24)
        )
        
        url = '/api/v1/auth/api/verify-phone/'
        data = {
            'country_code': '+1',
            'phone_number': '1234567890',
            'code': '123456'
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Check that user is now verified and active
        self.user.refresh_from_db()
        self.assertTrue(self.user.is_phone_verified)
        self.assertTrue(self.user.is_active) 


class PasswordResetAPITest(APITestCase):
    """Test password reset API endpoints"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='testpass123',
            is_active=True,
            is_email_verified=True
        )
    
    def test_forgot_password_success(self):
        """Test successful forgot password request"""
        url = '/api/v1/auth/api/forgot-password/'
        data = {
            'email': 'test@example.com'
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertIn('Password reset link has been sent', response.data['message'])
    
    def test_forgot_password_invalid_email(self):
        """Test forgot password with invalid email format"""
        url = '/api/v1/auth/api/forgot-password/'
        data = {
            'email': 'invalid-email'
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data['success'])
        self.assertIn('email', response.data['errors'])
    
    def test_forgot_password_nonexistent_email(self):
        """Test forgot password with non-existent email (should not reveal existence)"""
        url = '/api/v1/auth/api/forgot-password/'
        data = {
            'email': 'nonexistent@example.com'
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        # Should not reveal if email exists or not for security
    
    def test_reset_password_success(self):
        """Test successful password reset"""
        from .models import PasswordReset
        
        # Create a password reset token
        password_reset = PasswordReset.objects.create(
            user=self.user,
            token='valid-token-123',
            expires_at=timezone.now() + timezone.timedelta(hours=1)
        )
        
        url = '/api/v1/auth/api/reset-password/'
        data = {
            'token': 'valid-token-123',
            'new_password': 'newpassword123',
            'confirm_password': 'newpassword123'
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertIn('Password has been reset successfully', response.data['message'])
        
        # Verify password was actually changed
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('newpassword123'))
        
        # Verify token was marked as used
        password_reset.refresh_from_db()
        self.assertTrue(password_reset.is_used)
    
    def test_reset_password_invalid_token(self):
        """Test password reset with invalid token"""
        url = '/api/v1/auth/api/reset-password/'
        data = {
            'token': 'invalid-token',
            'new_password': 'newpassword123',
            'confirm_password': 'newpassword123'
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data['success'])
        self.assertIn('Invalid or expired reset token', response.data['message'])
    
    def test_reset_password_expired_token(self):
        """Test password reset with expired token"""
        from .models import PasswordReset
        
        # Create an expired password reset token
        password_reset = PasswordReset.objects.create(
            user=self.user,
            token='expired-token-123',
            expires_at=timezone.now() - timezone.timedelta(hours=1)
        )
        
        url = '/api/v1/auth/api/reset-password/'
        data = {
            'token': 'expired-token-123',
            'new_password': 'newpassword123',
            'confirm_password': 'newpassword123'
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data['success'])
        self.assertIn('Invalid or expired reset token', response.data['message'])
    
    def test_reset_password_password_mismatch(self):
        """Test password reset with mismatched passwords"""
        from .models import PasswordReset
        
        # Create a valid password reset token
        PasswordReset.objects.create(
            user=self.user,
            token='valid-token-123',
            expires_at=timezone.now() + timezone.timedelta(hours=1)
        )
        
        url = '/api/v1/auth/api/reset-password/'
        data = {
            'token': 'valid-token-123',
            'new_password': 'newpassword123',
            'confirm_password': 'differentpassword123'
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data['success'])
        self.assertIn('Passwords don\'t match', response.data['errors']['non_field_errors'][0])
    
    def test_reset_password_used_token(self):
        """Test password reset with already used token"""
        from .models import PasswordReset
        
        # Create a used password reset token
        password_reset = PasswordReset.objects.create(
            user=self.user,
            token='used-token-123',
            expires_at=timezone.now() + timezone.timedelta(hours=1),
            is_used=True
        )
        
        url = '/api/v1/auth/api/reset-password/'
        data = {
            'token': 'used-token-123',
            'new_password': 'newpassword123',
            'confirm_password': 'newpassword123'
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data['success'])
        self.assertIn('Invalid or expired reset token', response.data['message']) 


class ChangePasswordAPITest(APITestCase):
    """Test authenticated password change API endpoint"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='testpass123',
            is_active=True,
            is_email_verified=True
        )
        self.client.force_authenticate(user=self.user)
    
    def test_change_password_success(self):
        """Test successful password change"""
        url = '/api/v1/auth/api/change-password/'
        data = {
            'current_password': 'testpass123',
            'new_password': 'newpassword123',
            'confirm_password': 'newpassword123'
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertIn('Password changed successfully', response.data['message'])
        
        # Verify password was actually changed
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('newpassword123'))
    
    def test_change_password_incorrect_current_password(self):
        """Test password change with incorrect current password"""
        url = '/api/v1/auth/api/change-password/'
        data = {
            'current_password': 'wrongpassword',
            'new_password': 'newpassword123',
            'confirm_password': 'newpassword123'
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data['success'])
        self.assertIn('Current password is incorrect', response.data['message'])
    
    def test_change_password_password_mismatch(self):
        """Test password change with mismatched new passwords"""
        url = '/api/v1/auth/api/change-password/'
        data = {
            'current_password': 'testpass123',
            'new_password': 'newpassword123',
            'confirm_password': 'differentpassword'
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data['success'])
        self.assertIn('New passwords don\'t match', response.data['errors'])
    
    def test_change_password_same_as_current(self):
        """Test password change with same password as current"""
        url = '/api/v1/auth/api/change-password/'
        data = {
            'current_password': 'testpass123',
            'new_password': 'testpass123',
            'confirm_password': 'testpass123'
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data['success'])
        self.assertIn('New password must be different from current password', response.data['errors'])
    
    def test_change_password_short_password(self):
        """Test password change with password too short"""
        url = '/api/v1/auth/api/change-password/'
        data = {
            'current_password': 'testpass123',
            'new_password': 'short',
            'confirm_password': 'short'
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data['success'])
        self.assertIn('new_password', response.data['errors'])
    
    def test_change_password_unauthenticated(self):
        """Test password change without authentication"""
        self.client.force_authenticate(user=None)
        
        url = '/api/v1/auth/api/change-password/'
        data = {
            'current_password': 'testpass123',
            'new_password': 'newpassword123',
            'confirm_password': 'newpassword123'
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED) 