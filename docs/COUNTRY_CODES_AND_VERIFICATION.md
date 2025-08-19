# Country Codes and Email Verification System

This document describes the implementation of country codes for mobile number registration and email verification system in the Campix AI application.

## Overview

The system provides:
1. **Country Codes List**: Comprehensive list of 195+ countries with their phone country codes
2. **User Registration**: Enhanced registration with country code support and email verification
3. **Email Verification**: Required email verification before account activation
4. **Phone Number Validation**: Proper validation and formatting for international phone numbers

## Country Codes Utility

### Location
`utils/country_codes.py`

### Features
- **195+ Countries**: Complete list with names, ISO codes, and phone country codes
- **Search Functions**: Find countries by phone code, ISO code, or name
- **Phone Number Utilities**: Format and validate international phone numbers
- **Helper Functions**: Easy-to-use functions for common operations

### Usage Examples

```python
from utils.country_codes import (
    get_all_country_codes, get_country_by_code, 
    format_phone_number, validate_phone_number
)

# Get all country codes
countries = get_all_country_codes()

# Find country by phone code
us_country = get_country_by_code('+1')
# Returns: {'name': 'United States', 'iso': 'US', 'code': '+1'}

# Format phone number
formatted = format_phone_number('+1', '1234567890')
# Returns: '+11234567890'

# Validate phone number
is_valid = validate_phone_number('1234567890')
# Returns: True
```

## User Model Updates

### New Fields
- `country_code`: Country calling code (e.g., +1, +44)
- Enhanced `phone_number`: Better validation and formatting

### New Methods
- `full_phone_number`: Property to get complete phone number with country code
- `set_phone_number()`: Method to set phone number with proper formatting
- `get_country_info()`: Get country information based on country code

### Example Usage

```python
# Set phone number with country code
user.set_phone_number('+1', '1234567890')

# Get full phone number
full_number = user.full_phone_number  # Returns: +11234567890

# Get country information
country_info = user.get_country_info()
```

## API Endpoints

### Country Codes
```
GET /accounts/api/country-codes/
```
Returns list of all available country codes.

### User Registration
```
POST /accounts/api/register/
```
**Request Body:**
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

**Response:**
```json
{
    "success": true,
    "message": "User registered successfully. Please check your email for verification.",
    "data": {
        "user_id": "uuid",
        "email": "user@example.com",
        "username": "username"
    }
}
```

### Email Verification
```
POST /accounts/api/verify-email/
```
**Request Body:**
```json
{
    "email": "user@example.com",
    "code": "123456"
}
```

### Resend Verification
```
POST /accounts/api/resend-verification/
```
**Request Body:**
```json
{
    "email": "user@example.com"
}
```

### User Profile
```
GET /accounts/api/profile/
PUT /accounts/api/profile/
```

### User Status
```
GET /accounts/api/status/
```

## Email Verification Flow

1. **User Registration**: User registers with email and phone number
2. **Account Creation**: Account is created but marked as inactive
3. **Verification Email**: 6-digit code is sent to user's email
4. **Code Verification**: User enters the code to verify email
5. **Account Activation**: Account is activated and email marked as verified

## Phone Number Validation

### Format Requirements
- **Country Code**: Required when providing phone number
- **Phone Number**: 7-15 digits, no spaces or special characters
- **Validation**: Automatic validation during registration and updates

### Example Valid Formats
- Country Code: `+1`, Phone: `1234567890` → Full: `+11234567890`
- Country Code: `+44`, Phone: `7911123456` → Full: `+447911123456`

## Testing

### Run Tests
```bash
python manage.py test tests.test_country_codes
```

### Management Command
```bash
# Show total count
python manage.py populate_country_codes --count

# Display all codes
python manage.py populate_country_codes --display
```

## Configuration

### Email Settings
Ensure proper email configuration in `settings.py`:

```python
# Email configuration
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'your-smtp-host'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@domain.com'
EMAIL_HOST_PASSWORD = 'your-email-password'
DEFAULT_FROM_EMAIL = 'noreply@campix-ai.com'
```

### Phone Number Validation
Phone number validation is handled automatically by the serializers and model validators.

## Security Features

1. **Email Verification Required**: Users cannot access the system without verifying email
2. **Verification Code Expiry**: Codes expire after 24 hours
3. **Unique Constraints**: Email and phone number uniqueness enforced
4. **Input Validation**: Comprehensive validation for all inputs
5. **Rate Limiting**: Can be added to prevent abuse

## Future Enhancements

1. **SMS Verification**: Implement phone number verification via SMS
2. **Two-Factor Authentication**: Add 2FA using phone numbers
3. **Internationalization**: Support for multiple languages
4. **Phone Number Portability**: Handle phone number changes between countries
5. **Advanced Validation**: Integration with phone number validation libraries

## Troubleshooting

### Common Issues

1. **Email Not Sending**: Check email configuration and SMTP settings
2. **Verification Code Expired**: Use resend verification endpoint
3. **Invalid Country Code**: Ensure country code is in the format +XX
4. **Phone Number Already Exists**: Check for duplicate phone numbers

### Debug Commands

```bash
# Check country codes
python manage.py populate_country_codes --display

# Test email sending
python manage.py shell
>>> from django.core.mail import send_mail
>>> send_mail('Test', 'Test message', 'from@example.com', ['to@example.com'])
```

## Support

For issues or questions regarding the country codes and verification system, please refer to the development team or create an issue in the project repository. 