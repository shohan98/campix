# Campix AI Accounts API - Complete Documentation

This document provides comprehensive documentation for all Accounts API endpoints with Swagger/OpenAPI specifications.

## API Base URL
```
http://localhost:8000/api/v1/auth/api/
```

## Swagger UI Access
- **Swagger UI**: http://localhost:8000/swagger/
- **ReDoc**: http://localhost:8000/redoc/

## Response Format
All API responses follow a consistent format:

### Success Response
```json
{
    "success": true,
    "message": "Operation completed successfully",
    "data": {
        // Response data here
    }
}
```

### Error Response
```json
{
    "success": false,
    "message": "Error description",
    "errors": {
        // Field-specific errors (for validation failures)
    }
}
```

## API Endpoints

### 1. Country Codes

#### GET /country-codes/
**Description**: Get all available country codes for phone number registration

**Tags**: Country Codes

**Response**:
```json
{
    "success": true,
    "data": [
        {
            "name": "United States",
            "iso": "US",
            "code": "+1"
        }
    ],
    "count": 1
}
```

---

### 2. User Registration

#### POST /register/
**Description**: Register a new user with email or phone verification

**Tags**: Authentication

**Request Body**:
```json
{
    "email": "user@example.com",
    "username": "username",
    "password": "password123",
    "password_confirm": "password123",
    "first_name": "John",
    "last_name": "Doe",
    "country_code": "+1",
    "phone_number": "1234567890",
    "country": "United States",
    "profile_name": "John Doe"
}
```

**Responses**:

**201 Created** - User registered successfully:
```json
{
    "success": true,
    "message": "User registered successfully. Please check your email for verification.",
    "data": {
        "user_id": "uuid-string",
        "email": "user@example.com",
        "username": "username",
        "verification_type": "email"
    }
}
```

**400 Bad Request** - Validation errors:
```json
{
    "success": false,
    "errors": {
        "email": ["This field is required."],
        "password": ["This field is required."]
    }
}
```

**500 Internal Server Error** - Failed to send verification:
```json
{
    "success": false,
    "message": "Failed to send phone verification code."
}
```

---

### 3. Email Verification

#### POST /verify-email/
**Description**: Verify user email with verification code

**Tags**: Verification

**Request Body**:
```json
{
    "email": "user@example.com",
    "code": "123456"
}
```

**Responses**:

**200 OK** - Email verified successfully:
```json
{
    "success": true,
    "message": "Email verified successfully. Your account is now active.",
    "data": {
        "user_id": "uuid-string",
        "email": "user@example.com",
        "username": "username",
        "tokens": {
            "access": "jwt-access-token",
            "refresh": "jwt-refresh-token"
        }
    }
}
```

**400 Bad Request** - Invalid or expired code:
```json
{
    "success": false,
    "message": "Invalid or expired verification code."
}
```

---

### 4. Phone Verification

#### POST /verify-phone/
**Description**: Verify user phone number with verification code

**Tags**: Verification

**Request Body**:
```json
{
    "country_code": "+1",
    "phone_number": "1234567890",
    "code": "123456"
}
```

**Responses**:

**200 OK** - Phone verified successfully:
```json
{
    "success": true,
    "message": "Phone verified successfully. Your account is now active.",
    "data": {
        "user_id": "uuid-string",
        "email": "user@example.com",
        "username": "username",
        "tokens": {
            "access": "jwt-access-token",
            "refresh": "jwt-refresh-token"
        }
    }
}
```

**400 Bad Request** - Invalid or expired code:
```json
{
    "success": false,
    "message": "Invalid or expired verification code."
}
```

---

### 5. Email Login

#### POST /login/
**Description**: Login with email and password (only for verified users)

**Tags**: Authentication

**Request Body**:
```json
{
    "email": "user@example.com",
    "password": "password123"
}
```

**Responses**:

**200 OK** - Login successful:
```json
{
    "success": true,
    "message": "Login successful.",
    "data": {
        "user_id": "uuid-string",
        "email": "user@example.com",
        "username": "username",
        "is_email_verified": true,
        "is_phone_verified": false,
        "tokens": {
            "access": "jwt-access-token",
            "refresh": "jwt-refresh-token"
        }
    }
}
```

**400 Bad Request** - Validation errors:
```json
{
    "success": false,
    "errors": {
        "email": ["This field is required."],
        "password": ["This field is required."]
    }
}
```

**401 Unauthorized** - Invalid credentials:
```json
{
    "success": false,
    "message": "Invalid email or password."
}
```

**403 Forbidden** - User not verified:
```json
{
    "success": false,
    "message": "Please verify your email or phone number before logging in."
}
```

---

### 6. Google OAuth Login

#### POST /google-login/
**Description**: Login or register with Google OAuth

**Tags**: Authentication

**Request Body**:
```json
{
    "google_id": "google_user_id",
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "profile_picture": "https://example.com/photo.jpg"
}
```

**Responses**:

**200 OK** - Google login successful:
```json
{
    "success": true,
    "message": "Google login successful.",
    "data": {
        "user_id": "uuid-string",
        "email": "user@example.com",
        "username": "username",
        "is_email_verified": true,
        "is_phone_verified": false,
        "tokens": {
            "access": "jwt-access-token",
            "refresh": "jwt-refresh-token"
        }
    }
}
```

**400 Bad Request** - Validation errors:
```json
{
    "success": false,
    "errors": {
        "google_id": ["This field is required."],
        "email": ["This field is required."]
    }
}
```

---

### 7. Facebook OAuth Login

#### POST /facebook-login/
**Description**: Login or register with Facebook OAuth

**Tags**: Authentication

**Request Body**:
```json
{
    "facebook_id": "facebook_user_id",
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "profile_picture": "https://example.com/photo.jpg"
}
```

**Responses**:

**200 OK** - Facebook login successful:
```json
{
    "success": true,
    "message": "Facebook login successful.",
    "data": {
        "user_id": "uuid-string",
        "email": "user@example.com",
        "username": "username",
        "is_email_verified": true,
        "is_phone_verified": false,
        "tokens": {
            "access": "jwt-access-token",
            "refresh": "jwt-refresh-token"
        }
    }
}
```

**400 Bad Request** - Validation errors:
```json
{
    "success": false,
    "errors": {
        "facebook_id": ["This field is required."],
        "email": ["This field is required."]
    }
}
```

---

### 8. Resend Verification

#### POST /resend-verification/
**Description**: Resend verification code via email or SMS

**Tags**: Verification

**Request Body**:
```json
{
    "user_id": "uuid-string",
    "verification_type": "email"
}
```
OR
```json
{
    "user_id": "uuid-string",
    "verification_type": "phone"
}
```

**Responses**:

**200 OK** - Verification code sent successfully:
```json
{
    "success": true,
    "message": "Verification code sent successfully."
}
```

**400 Bad Request** - Already verified or validation errors:
```json
{
    "success": false,
    "message": "Email is already verified."
}
```

**404 Not Found** - User not found:
```json
{
    "success": false,
    "message": "User with this email not found."
}
```

**500 Internal Server Error** - Failed to send:
```json
{
    "success": false,
    "message": "Failed to send verification email."
}
```

---

### 9. User Profile

#### GET /profile/
**Description**: Get user profile

**Tags**: User Management

**Authentication**: Required (JWT token)

**Responses**:

**200 OK** - Profile retrieved successfully:
```json
{
    "success": true,
    "data": {
        "id": "uuid-string",
        "email": "user@example.com",
        "username": "username",
        "first_name": "John",
        "last_name": "Doe",
        "country_code": "+1",
        "phone_number": "1234567890",
        "country": "United States",
        "profile_name": "John Doe",
        "profile_picture": "profile_pictures/photo.jpg",
        "is_email_verified": true,
        "is_phone_verified": false
    }
}
```

**401 Unauthorized** - Authentication required:
```json
{
    "detail": "Authentication credentials were not provided."
}
```

#### PUT/PATCH /profile/
**Description**: Update user profile

**Tags**: User Management

**Authentication**: Required (JWT token)

**Request Body**:
```json
{
    "first_name": "John",
    "last_name": "Doe",
    "country_code": "+1",
    "phone_number": "1234567890",
    "country": "United States",
    "profile_name": "John Doe"
}
```

**Responses**:

**200 OK** - Profile updated successfully:
```json
{
    "success": true,
    "data": {
        // Updated profile data
    }
}
```

**400 Bad Request** - Validation errors:
```json
{
    "success": false,
    "errors": {
        "phone_number": ["Invalid phone number format."]
    }
}
```

---

### 10. User Status

#### GET /status/
**Description**: Get user verification and account status

**Tags**: User Management

**Authentication**: Required (JWT token)

**Responses**:

**200 OK** - User status retrieved successfully:
```json
{
    "success": true,
    "data": {
        "user_id": "uuid-string",
        "email": "user@example.com",
        "username": "username",
        "is_email_verified": true,
        "is_phone_verified": false,
        "is_verified": true,
        "is_active": true,
        "country_code": "+1",
        "phone_number": "1234567890",
        "full_phone_number": "+11234567890"
    }
}
```

**401 Unauthorized** - Authentication required:
```json
{
    "detail": "Authentication credentials were not provided."
}
```

---

## Authentication

### JWT Tokens
- **Access Token**: Used for API authentication (expires in 1 hour by default)
- **Refresh Token**: Used to get new access tokens (expires in 7 days by default)

### Token Usage
Include the access token in the Authorization header:
```
Authorization: Bearer <access_token>
```

## Error Handling

### HTTP Status Codes
- **200**: Success
- **201**: Created
- **400**: Bad Request (validation errors)
- **401**: Unauthorized (authentication required)
- **403**: Forbidden (insufficient permissions)
- **404**: Not Found
- **500**: Internal Server Error

### Common Error Messages
- `"Invalid email or password."` - Login failed
- `"Please verify your email or phone number before logging in."` - User not verified
- `"Invalid or expired verification code."` - Verification failed
- `"Email/Phone is already verified."` - Already verified

## Field Validation

### Email
- Must be valid email format
- Must be unique across the system

### Password
- Minimum 8 characters
- Must match password_confirm

### Phone Number
- Must include country code
- Must be valid format for the country
- Must be unique across the system

### Username
- Must be unique across the system

## Verification Flow

1. **Registration**: User registers with email and/or phone
2. **Verification Code**: 6-digit code sent via email/SMS
3. **Verification**: User enters code to verify account
4. **Activation**: Account becomes active and user receives JWT tokens
5. **Authentication Complete**: User can now access protected endpoints

## Password Management

### Password Reset (Unverified Users)
1. **Forgot Password**: User requests password reset via email
2. **Reset Link**: Email sent with secure reset token
3. **Reset Password**: User uses token to set new password

### Password Change (Authenticated Users)
1. **Change Password**: Authenticated user changes password directly
2. **Current Password Verification**: Requires current password for security
3. **Session Invalidation**: All existing sessions are invalidated
4. **Re-authentication**: User must login again with new password

## OAuth Integration

### Google OAuth
- Automatically verifies email
- Links to existing accounts by email
- Creates new accounts if none exist

### Facebook OAuth
- Same functionality as Google OAuth
- Automatically verifies email
- Links to existing accounts by email

## Security Features

- **Custom Authentication Backend**: Only verified users can authenticate
- **JWT Tokens**: Secure token-based authentication
- **Password Validation**: Django's built-in password validators
- **Rate Limiting**: Built-in protection against brute force attacks
- **Input Validation**: Comprehensive field validation and sanitization

## Testing

### Run Tests
```bash
python manage.py test apps.accounts.tests
```

### Test Coverage
- User model functionality
- Authentication backend
- API endpoints
- OAuth functionality
- Verification processes

## Development Notes

- Phone verification currently prints codes to console (implement SMS service for production)
- OAuth accounts are automatically verified (trusted providers)
- Users can link multiple OAuth accounts to the same email
- Verification codes expire after 24 hours
- JWT tokens have configurable expiration times
- All responses follow consistent format for better client integration
- **Complete Auth Flow**: Users receive JWT tokens immediately after successful verification, completing the authentication process

**400 Bad Request** - Invalid or expired token:
```json
{
    "success": false,
    "message": "Invalid or expired reset token."
}
```

---

### 11. Change Password (Authenticated)

#### POST /change-password/
**Description**: Change password for authenticated user (requires current password verification)

**Tags**: Authentication

**Authentication**: Required (JWT token)

**Request Body**:
```json
{
    "current_password": "oldpassword123",
    "new_password": "newpassword123",
    "confirm_password": "newpassword123"
}
```

**Responses**:

**200 OK** - Password changed successfully:
```json
{
    "success": true,
    "message": "Password changed successfully. Please login again with your new password."
}
```

**400 Bad Request** - Validation errors or incorrect current password:
```json
{
    "success": false,
    "message": "Current password is incorrect."
}
```

**401 Unauthorized** - Authentication required:
```json
{
    "detail": "Authentication credentials were not provided."
}
```

**Security Features**:
- Requires current password verification
- Invalidates all existing sessions after password change
- New password must be different from current password
- User must login again after password change

---

### 12. User Profile