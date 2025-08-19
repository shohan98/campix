# Password Reset API Documentation

This document describes the password reset functionality available in the Campix AI accounts API.

## Overview

The password reset system consists of two main endpoints:
1. **Forgot Password** - Request a password reset link
2. **Reset Password** - Use the reset token to set a new password

## Endpoints

### 1. Forgot Password

**Endpoint:** `POST /api/v1/auth/api/forgot-password/`

**Description:** Request a password reset for a registered email address. The system will send a password reset link to the provided email.

**Request Body:**
```json
{
    "email": "user@example.com"
}
```

**Response (Success - 200):**
```json
{
    "success": true,
    "message": "Password reset link has been sent to your email."
}
```

**Response (Validation Error - 400):**
```json
{
    "success": false,
    "errors": {
        "email": ["This field is required."]
    }
}
```

**Security Features:**
- The API always returns a success message regardless of whether the email exists
- This prevents email enumeration attacks
- Password reset tokens expire after 24 hours

### 2. Reset Password

**Endpoint:** `POST /api/v1/auth/api/reset-password/`

**Description:** Reset the user's password using a valid reset token received via email.

**Request Body:**
```json
{
    "token": "reset-token-from-email",
    "new_password": "newpassword123",
    "confirm_password": "newpassword123"
}
```

**Response (Success - 200):**
```json
{
    "success": true,
    "message": "Password has been reset successfully. You can now login with your new password."
}
```

**Response (Invalid Token - 400):**
```json
{
    "success": false,
    "message": "Invalid or expired reset token."
}
```

**Response (Password Mismatch - 400):**
```json
{
    "success": false,
    "errors": {
        "non_field_errors": ["Passwords don't match."]
    }
}
```

## Password Requirements

- Minimum length: 8 characters
- Passwords are securely hashed using Django's built-in password hashing
- Old passwords are invalidated after reset

## Token Security

- Tokens are cryptographically secure (32 bytes of random data)
- Tokens expire after 24 hours
- Tokens can only be used once
- Used tokens are marked as invalid

## Email Template

The password reset email includes:
- Personalized greeting with username
- Clear instructions
- Reset link with token
- Expiration information
- Security notice

## Frontend Integration

The reset link format is:
```
{FRONTEND_URL}/reset-password?token={TOKEN}
```

Example:
```
http://localhost:3000/reset-password?token=abc123...
```

## Error Handling

Common error scenarios:
1. **Invalid email format** - Returns validation error
2. **Non-existent email** - Returns success (security feature)
3. **Expired token** - Returns "Invalid or expired reset token"
4. **Used token** - Returns "Invalid or expired reset token"
5. **Password mismatch** - Returns validation error

## Testing

Run the test suite to verify functionality:
```bash
python manage.py test apps.accounts.tests.PasswordResetAPITest
```

## Configuration

Required settings in `campix/settings.py`:
```python
# Email settings
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-app-password'
DEFAULT_FROM_EMAIL = 'noreply@campix.ai'

# Frontend URL for reset links
FRONTEND_URL = 'http://localhost:3000'
```

## Security Considerations

1. **Rate Limiting**: Consider implementing rate limiting for forgot password requests
2. **Token Expiration**: 24-hour expiration balances security with user experience
3. **Email Validation**: Always validate email format before processing
4. **Logging**: Log password reset attempts for security monitoring
5. **HTTPS**: Ensure all API calls use HTTPS in production

## Usage Examples

### JavaScript/Fetch
```javascript
// Forgot Password
const forgotPassword = async (email) => {
    const response = await fetch('/api/v1/auth/api/forgot-password/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email })
    });
    return response.json();
};

// Reset Password
const resetPassword = async (token, newPassword, confirmPassword) => {
    const response = await fetch('/api/v1/auth/api/reset-password/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            token,
            new_password: newPassword,
            confirm_password: confirmPassword
        })
    });
    return response.json();
};
```

### Python/Requests
```python
import requests

# Forgot Password
def forgot_password(email):
    response = requests.post(
        'http://localhost:8000/api/v1/auth/api/forgot-password/',
        json={'email': email}
    )
    return response.json()

# Reset Password
def reset_password(token, new_password, confirm_password):
    response = requests.post(
        'http://localhost:8000/api/v1/auth/api/reset-password/',
        json={
            'token': token,
            'new_password': new_password,
            'confirm_password': confirm_password
        }
    )
    return response.json()
``` 