"""
Example usage of the Campix AI Accounts API

This script demonstrates how to use the various authentication and verification endpoints.
You can run this script to test the API functionality.
"""

import requests
import json

# Base URL for the API
BASE_URL = "http://localhost:8000/api/v1/auth/api"

def print_response(response, title):
    """Print formatted API response"""
    print(f"\n{'='*50}")
    print(f"{title}")
    print(f"{'='*50}")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print(f"{'='*50}")

def test_country_codes():
    """Test getting country codes"""
    print("Testing Country Codes API...")
    response = requests.get(f"{BASE_URL}/country-codes/")
    print_response(response, "Country Codes Response")

def test_user_registration():
    """Test user registration"""
    print("Testing User Registration...")
    
    # Test registration with email only
    email_data = {
        "email": "test@example.com",
        "username": "testuser",
        "password": "testpass123",
        "password_confirm": "testpass123",
        "first_name": "Test",
        "last_name": "User",
        "country": "United States",
        "profile_name": "Test User"
    }
    
    response = requests.post(f"{BASE_URL}/register/", json=email_data)
    print_response(response, "Email Registration Response")
    
    # Test registration with phone number
    phone_data = {
        "email": "phone@example.com",
        "username": "phoneuser",
        "password": "testpass123",
        "password_confirm": "testpass123",
        "first_name": "Phone",
        "last_name": "User",
        "country_code": "+1",
        "phone_number": "1234567890",
        "country": "United States",
        "profile_name": "Phone User"
    }
    
    response = requests.post(f"{BASE_URL}/register/", json=phone_data)
    print_response(response, "Phone Registration Response")

def test_google_oauth():
    """Test Google OAuth login"""
    print("Testing Google OAuth Login...")
    
    google_data = {
        "google_id": "google123456",
        "email": "google@example.com",
        "first_name": "Google",
        "last_name": "User",
        "profile_picture": "https://example.com/photo.jpg"
    }
    
    response = requests.post(f"{BASE_URL}/google-login/", json=google_data)
    print_response(response, "Google OAuth Response")

def test_facebook_oauth():
    """Test Facebook OAuth login"""
    print("Testing Facebook OAuth Login...")
    
    facebook_data = {
        "facebook_id": "fb123456",
        "email": "facebook@example.com",
        "first_name": "Facebook",
        "last_name": "User",
        "profile_picture": "https://example.com/photo.jpg"
    }
    
    response = requests.post(f"{BASE_URL}/facebook-login/", json=facebook_data)
    print_response(response, "Facebook OAuth Response")

def test_email_verification():
    """Test email verification (you'll need to get the code from console/email)"""
    print("Testing Email Verification...")
    
    # Note: You need to get the actual verification code from the console output
    # or email after registration
    # Upon successful verification, you'll receive JWT tokens to complete the auth flow
    verification_data = {
        "email": "test@example.com",
        "code": "123456"  # Replace with actual code
    }
    
    response = requests.post(f"{BASE_URL}/verify-email/", json=verification_data)
    print_response(response, "Email Verification Response")

def test_phone_verification():
    """Test phone verification (you'll need to get the code from console/SMS)"""
    print("Testing Phone Verification...")
    
    # Note: You need to get the actual verification code from the console output
    # or SMS after registration
    # Upon successful verification, you'll receive JWT tokens to complete the auth flow
    verification_data = {
        "country_code": "+1",
        "phone_number": "1234567890",
        "code": "123456"  # Replace with actual code
    }
    
    response = requests.post(f"{BASE_URL}/verify-phone/", json=verification_data)
    print_response(response, "Phone Verification Response")

def test_email_login():
    """Test email login (only works for verified users)"""
    print("Testing Email Login...")
    
    login_data = {
        "email": "test@example.com",
        "password": "testpass123"
    }
    
    response = requests.post(f"{BASE_URL}/login/", json=login_data)
    print_response(response, "Email Login Response")

def test_resend_verification():
    """Test resending verification codes"""
    print("Testing Resend Verification...")
    
    # Resend email verification
    email_data = {"user_id": "test-user-uuid", "verification_type": "email"}
    response = requests.post(f"{BASE_URL}/resend-verification/", json=email_data)
    print_response(response, "Resend Email Verification Response")
    
    # Resend phone verification
    phone_data = {
        "user_id": "test-user-uuid",
        "verification_type": "phone"
    }
    response = requests.post(f"{BASE_URL}/resend-verification/", json=phone_data)
    print_response(response, "Resend Phone Verification Response")

def test_change_password():
    """Test authenticated password change (requires login first)"""
    print("Testing Change Password...")
    
    # Note: This requires authentication. You need to login first and get a token
    # Then include the token in the Authorization header
    
    change_password_data = {
        "current_password": "oldpassword123",
        "new_password": "newpassword123",
        "confirm_password": "newpassword123"
    }
    
    # Example with authentication header (replace with actual token)
    headers = {
        "Authorization": "Bearer your-jwt-token-here",
        "Content-Type": "application/json"
    }
    
    response = requests.post(
        f"{BASE_URL}/change-password/", 
        json=change_password_data,
        headers=headers
    )
    print_response(response, "Change Password Response")

def main():
    """Run all tests"""
    print("Campix AI Accounts API - Example Usage")
    print("Make sure the Django server is running on localhost:8000")
    
    try:
        # Test basic functionality
        test_country_codes()
        
        # Test registration
        test_user_registration()
        
        # Test OAuth
        test_google_oauth()
        test_facebook_oauth()
        
        # Test verification (will fail without actual codes)
        test_email_verification()
        test_phone_verification()
        
        # Test login (will fail for unverified users)
        test_email_login()
        
        # Test resend verification
        test_resend_verification()
        
        # Test change password
        test_change_password()
        
        print("\n\nAll tests completed!")
        print("\nNote: Some tests may fail because:")
        print("1. Verification codes are hardcoded (replace with actual codes)")
        print("2. Users need to be verified before they can login")
        print("3. Server needs to be running with proper configuration")
        
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the server.")
        print("Make sure the Django server is running on localhost:8000")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main() 