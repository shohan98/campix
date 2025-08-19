# Session Management API Documentation

This document describes the API endpoints for managing user sessions in the Campix AI application.

## Overview

The session management API allows users to:
- View all their active sessions across different devices and browsers
- Log out from specific sessions
- Log out from all sessions except the current one
- Monitor session activity and location information

## Authentication

All session management endpoints require authentication. Include the JWT access token in the Authorization header:

```
Authorization: Bearer <your-access-token>
```

## Endpoints

### 1. Get User Sessions

**Endpoint:** `GET /api/accounts/sessions/`

**Description:** Retrieve all active sessions for the authenticated user.

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "id": "uuid-string",
      "browser": "Mozilla Firefox",
      "browser_display": "Mozilla Firefox",
      "device_type": "desktop",
      "ip_address": "224.0.1.1",
      "location": "Québec, Canada",
      "location_display": "Québec, Canada",
      "country": "Canada",
      "city": "Québec",
      "last_activity": "2024-01-15T10:30:00Z",
      "created_at": "2024-01-10T09:00:00Z",
      "is_active": true,
      "is_current_session": true,
      "activity_status": "Current Session",
      "login_method": "email"
    }
  ],
  "count": 1
}
```

### 2. Logout Specific Session

**Endpoint:** `POST /api/accounts/sessions/logout/`

**Description:** Log out from a specific session by session ID.

**Request Body:**
```json
{
  "session_id": "uuid-string"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Session logged out successfully."
}
```

### 3. Logout All Sessions

**Endpoint:** `POST /api/accounts/sessions/logout-all/`

**Description:** Log out from all sessions except the current one.

**Request Body:**
```json
{
  "confirm": true
}
```

**Response:**
```json
{
  "success": true,
  "message": "All other sessions have been logged out successfully. (3 sessions affected)"
}
```

## Error Responses

### 401 Unauthorized
```json
{
  "success": false,
  "message": "Authentication credentials were not provided."
}
```

### 400 Bad Request
```json
{
  "success": false,
  "errors": {
    "session_id": ["This field is required."]
  }
}
```

### 403 Forbidden
```json
{
  "success": false,
  "message": "Cannot log out current session."
}
```

### 404 Not Found
```json
{
  "success": false,
  "message": "Session not found."
}
```

## Session Data Collection

When a user logs in, the system automatically collects:

1. **Browser Information:**
   - Browser name and version
   - Device type (desktop, mobile, tablet)
   - User agent string

2. **Network Information:**
   - IP address
   - Geographic location (if available)

3. **Session Information:**
   - Login method (email, Google, Facebook)
   - Session creation time
   - Session expiration time (30 days by default)

## Session Cleanup

Expired sessions are automatically marked as inactive. You can manually clean up expired sessions using the management command:

```bash
python manage.py cleanup_sessions
```

To see what would be cleaned up without actually doing it:

```bash
python manage.py cleanup_sessions --dry-run
```

## Security Considerations

1. **Session Isolation:** Users can only see and manage their own sessions
2. **Current Session Protection:** Users cannot log out their current session
3. **Token Invalidation:** When sessions are logged out, associated JWT refresh tokens are blacklisted
4. **Activity Tracking:** Session activity is updated on each request for authenticated users

## Integration Notes

1. **Geolocation:** The current implementation uses placeholder location data. In production, integrate with a geolocation service like:
   - ipapi.co
   - ipstack.com
   - maxmind.com

2. **SMS Integration:** For phone verification, integrate with an SMS service provider like:
   - Twilio
   - AWS SNS
   - MessageBird

3. **Middleware:** The `SessionTrackingMiddleware` automatically updates session activity. Add it to your Django settings:

```python
MIDDLEWARE = [
    # ... other middleware
    'apps.accounts.middleware.SessionTrackingMiddleware',
]
``` 