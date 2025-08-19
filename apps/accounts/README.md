# Accounts API Documentation

This module provides comprehensive user authentication, registration, and verification functionality for the Campix AI platform.

## Features

- **User Registration**: Email and phone-based registration
- **Dual Verification**: Users can verify either email OR phone number
- **Email Login**: Traditional email/password authentication
- **OAuth Integration**: Google and Facebook login support
- **Security**: Unverified users cannot login
- **JWT Tokens**: Secure authentication with refresh tokens
- **Swagger Documentation**: Complete OpenAPI documentation for all endpoints

## API Documentation

### Swagger UI
- **Swagger UI**: http://localhost:8000/swagger/
- **ReDoc**: http://localhost:8000/redoc/

### Complete API Documentation
For detailed API documentation with request/response examples, see [API_DOCUMENTATION.md](API_DOCUMENTATION.md)

## API Endpoints

### Authentication

#### 1. User Registration
- **URL**: `POST /api/v1/auth/api/register/`
- **Description**: Register a new user with email or phone verification
- **Request Body**:
  ```json
  {
    "email": "user@example.com",
    "username": "username",
    "password": "password123",
    "password_confirm": "password123",
    "first_name": "John",
    "last_name": "Doe",
    "country_code": "+1",  // Optional
    "phone_number": "1234567890",  // Optional
    "country": "United States",
    "profile_name": "John Doe"
  }
  ```
- **Response**: Returns verification type (email or phone) and user details

#### 2. Email Login
- **URL**: `POST /api/v1/auth/api/login/`
- **Description**: Login with email and password (only for verified users)
- **Request Body**:
  ```json
  {
    "email": "user@example.com",
    "password": "password123"
  }
  ```
- **Response**: JWT access and refresh tokens

#### 3. Google OAuth Login
- **URL**: `POST /api/v1/auth/api/google-login/`
- **Description**: Login or register with Google OAuth
- **Request Body**:
  ```json
  {
    "google_id": "google_user_id",
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "profile_picture": "https://example.com/photo.jpg"
  }
  ```
- **Response**: JWT tokens and user details

#### 4. Facebook OAuth Login
- **URL**: `POST /api/v1/auth/api/facebook-login/`
- **Description**: Login or register with Facebook OAuth
- **Request Body**:
  ```json
  {
    "facebook_id": "facebook_user_id",
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "profile_picture": "https://example.com/photo.jpg"
  }
  ```
- **Response**: JWT tokens and user details

### Verification

#### 5. Email Verification
- **URL**: `POST /api/v1/auth/api/verify-email/`
- **Description**: Verify email with verification code
- **Request Body**:
  ```json
  {
    "email": "user@example.com",
    "code": "123456"
  }
  ```

#### 6. Phone Verification
- **URL**: `POST /api/v1/auth/api/verify-phone/`
- **Description**: Verify phone with verification code
- **Request Body**:
  ```json
  {
    "country_code": "+1",
    "phone_number": "1234567890",
    "code": "123456"
  }
  ```

#### 7. Resend Verification
- **URL**: `POST /api/v1/auth/api/resend-verification/`
- **Description**: Resend verification code via email or SMS
- **Request Body** (either email OR phone):
  ```json
  {
    "email": "user@example.com"
  }
  ```
  OR
  ```json
  {
    "country_code": "+1",
    "phone_number": "1234567890"
  }
  ```

### User Management

#### 8. User Profile
- **URL**: `GET/PUT/PATCH /api/v1/auth/api/profile/`
- **Description**: Get or update user profile
- **Authentication**: Required (JWT token)

#### 9. User Status
- **URL**: `GET /api/v1/auth/api/status/`
- **Description**: Get user verification and account status
- **Authentication**: Required (JWT token)

#### 10. Country Codes
- **URL**: `GET /api/v1/auth/api/country-codes/`
- **Description**: Get list of all supported country codes
- **Authentication**: Not required

## Verification Logic

### Key Points:
1. **Either/Or Verification**: Users only need to verify email OR phone, not both
2. **Account Activation**: Users are inactive until verification
3. **Login Restriction**: Unverified users cannot login
4. **OAuth Pre-verification**: Google/Facebook accounts are automatically verified

### Verification Flow:
1. User registers with email and/or phone
2. Verification code is sent via email or SMS
3. User enters verification code
4. Account is activated and user can login

## Security Features

- **Custom Authentication Backend**: Only verified users can authenticate
- **JWT Tokens**: Secure token-based authentication
- **Password Validation**: Django's built-in password validators
- **Rate Limiting**: Built-in protection against brute force attacks

## Configuration

### Required Environment Variables:
```bash
# Email Configuration
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password

# SMS Configuration (Twilio)
TWILIO_ACCOUNT_SID=your-twilio-account-sid
TWILIO_AUTH_TOKEN=your-twilio-auth-token
TWILIO_PHONE_NUMBER=your-twilio-phone-number

# OAuth Configuration
GOOGLE_OAUTH2_CLIENT_ID=your-google-client-id
GOOGLE_OAUTH2_CLIENT_SECRET=your-google-client-secret
FACEBOOK_APP_ID=your-facebook-app-id
FACEBOOK_APP_SECRET=your-facebook-app-secret
```

### Django Settings:
```python
# Custom User Model
AUTH_USER_MODEL = 'accounts.User'

# Custom Authentication Backends
AUTHENTICATION_BACKENDS = [
    'apps.accounts.backends.VerifiedUserBackend',
    'django.contrib.auth.backends.ModelBackend',
]

# JWT Configuration
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
}
```

## Testing

Run the test suite:
```bash
python manage.py test apps.accounts.tests
```

## Dependencies

- Django 5.2+
- Django REST Framework 3.14+
- djangorestframework-simplejwt 5.3+
- Twilio (for SMS verification)
- Pillow (for image processing)

## Notes

- Phone verification currently prints codes to console (implement SMS service for production)
- OAuth accounts are automatically verified (trusted providers)
- Users can link multiple OAuth accounts to the same email
- Verification codes expire after 24 hours
- JWT tokens have configurable expiration times 