# OAuth Setup Guide for Google & Facebook Login

## 🚨 IMPORTANT: Security Fix Applied

Your previous OAuth implementation was **insecure** because it trusted user-provided data without verification. This has been fixed with proper server-side OAuth verification.

## 🔐 What Changed

### Before (Insecure):
- Frontend sent `google_id`, `email`, `first_name`, etc.
- Backend trusted this data without verification
- Anyone could fake a `google_id` and access accounts

### After (Secure):
- Frontend sends `authorization_code` or `id_token`
- Backend verifies with Google/Facebook servers
- Only authenticated users can access accounts

## 📋 Required Environment Variables

Add these to your `.env` file:

```bash
# Google OAuth
GOOGLE_OAUTH2_CLIENT_ID=your-google-client-id
GOOGLE_OAUTH2_CLIENT_SECRET=your-google-client-secret
GOOGLE_OAUTH2_REDIRECT_URI=http://localhost:3000/auth/google/callback

# Facebook OAuth
FACEBOOK_APP_ID=your-facebook-app-id
FACEBOOK_APP_SECRET=your-facebook-app-secret
FACEBOOK_OAUTH_REDIRECT_URI=http://localhost:3000/auth/facebook/callback
```

## 🏗️ Frontend OAuth Flow

### 1. Google OAuth Flow

```javascript
// 1. Redirect user to Google OAuth
const googleAuthUrl = `https://accounts.google.com/o/oauth2/v2/auth?` +
  `client_id=${GOOGLE_CLIENT_ID}` +
  `&redirect_uri=${REDIRECT_URI}` +
  `&response_type=code` +
  `&scope=openid email profile` +
  `&access_type=offline`;

window.location.href = googleAuthUrl;

// 2. Handle callback (in your callback component)
const urlParams = new URLSearchParams(window.location.search);
const authorizationCode = urlParams.get('code');

if (authorizationCode) {
  // 3. Send authorization code to your backend
  const response = await fetch('/api/google-login/', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      authorization_code: authorizationCode
    })
  });
  
  const data = await response.json();
  // Handle login success
}
```

### 2. Facebook OAuth Flow

```javascript
// 1. Redirect user to Facebook OAuth
const facebookAuthUrl = `https://www.facebook.com/v18.0/dialog/oauth?` +
  `client_id=${FACEBOOK_APP_ID}` +
  `&redirect_uri=${REDIRECT_URI}` +
  `&response_type=code` +
  `&scope=email,public_profile`;

window.location.href = facebookAuthUrl;

// 2. Handle callback (in your callback component)
const urlParams = new URLSearchParams(window.location.search);
const authorizationCode = urlParams.get('code');

if (authorizationCode) {
  // 3. Send authorization code to your backend
  const response = await fetch('/api/facebook-login/', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      authorization_code: authorizationCode
    })
  });
  
  const data = await response.json();
  // Handle login success
}
```

## 🔧 Backend API Endpoints

### Google Login
- **URL**: `POST /api/google-login/`
- **Body**: 
  ```json
  {
    "authorization_code": "4/0AfJohXn...",
    "id_token": null
  }
  ```
  OR
  ```json
  {
    "authorization_code": null,
    "id_token": "eyJhbGciOiJSUzI1NiIs..."
  }
  ```

### Facebook Login
- **URL**: `POST /api/facebook-login/`
- **Body**:
  ```json
  {
    "authorization_code": "AQBx...",
    "access_token": null
  }
  ```
  OR
  ```json
  {
    "authorization_code": null,
    "access_token": "EAA..."
  }
  ```

## 🚀 Setup Steps

### 1. Google OAuth Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable Google+ API and Google OAuth2 API
4. Go to "Credentials" → "Create Credentials" → "OAuth 2.0 Client IDs"
5. Set Application Type to "Web application"
6. Add authorized redirect URIs:
   - `http://localhost:3000/auth/google/callback` (development)
   - `https://yourdomain.com/auth/google/callback` (production)
7. Copy Client ID and Client Secret to your `.env` file

### 2. Facebook OAuth Setup

1. Go to [Facebook Developers](https://developers.facebook.com/)
2. Create a new app or select existing one
3. Add Facebook Login product
4. Go to "Facebook Login" → "Settings"
5. Add Valid OAuth Redirect URIs:
   - `http://localhost:3000/auth/facebook/callback` (development)
   - `https://yourdomain.com/auth/facebook/callback` (production)
6. Copy App ID and App Secret to your `.env` file

## 🔒 Security Features

### Server-Side Verification
- **Google**: Verifies ID token with Google's servers
- **Facebook**: Verifies access token with Facebook's Graph API
- **No Trust**: Never trusts user-provided OAuth data

### Token Validation
- **Expiration Check**: Verifies tokens haven't expired
- **Audience Check**: Ensures tokens are for your app
- **Signature Verification**: Cryptographically verifies token authenticity

### User Creation
- **Automatic Verification**: OAuth users are pre-verified
- **Account Linking**: Links OAuth accounts to existing email accounts
- **Unique Usernames**: Generates unique usernames for OAuth users

## 📱 Alternative: Mobile OAuth Flow

For mobile apps, you can also use ID tokens directly:

### Google (Mobile)
```json
{
  "id_token": "eyJhbGciOiJSUzI1NiIs..."
}
```

### Facebook (Mobile)
```json
{
  "access_token": "EAA..."
}
```

## 🧪 Testing

### Test with Postman
1. Get authorization code from OAuth flow
2. Send POST request to `/api/google-login/` or `/api/facebook-login/`
3. Verify response contains JWT tokens

### Test with Frontend
1. Implement OAuth redirect flow
2. Handle callback and send code to backend
3. Verify user creation and login

## 🚨 Common Issues

### 1. "Invalid redirect URI"
- Check redirect URI in Google/Facebook console
- Ensure exact match with your `.env` settings

### 2. "Client ID mismatch"
- Verify `GOOGLE_OAUTH2_CLIENT_ID` matches Google console
- Verify `FACEBOOK_APP_ID` matches Facebook console

### 3. "Authorization code expired"
- Authorization codes expire quickly (usually 5-10 minutes)
- Implement proper error handling in frontend

### 4. "Invalid scope"
- Google: Use `openid email profile`
- Facebook: Use `email,public_profile`

## 📚 Additional Resources

- [Google OAuth 2.0 Documentation](https://developers.google.com/identity/protocols/oauth2)
- [Facebook Login Documentation](https://developers.facebook.com/docs/facebook-login/)
- [OAuth 2.0 Security Best Practices](https://tools.ietf.org/html/rfc6819)

## 🔄 Migration from Old System

If you have existing users with the old OAuth system:

1. **Don't delete old data** - keep `google_id` and `facebook_id` fields
2. **Update frontend** - implement new OAuth flow
3. **Test thoroughly** - ensure existing users can still login
4. **Monitor logs** - watch for any OAuth errors

## ✅ Checklist

- [ ] Set up Google OAuth in Google Cloud Console
- [ ] Set up Facebook OAuth in Facebook Developers
- [ ] Add environment variables to `.env`
- [ ] Update frontend OAuth flow
- [ ] Test authorization code flow
- [ ] Test ID token flow (mobile)
- [ ] Verify user creation and login
- [ ] Test account linking
- [ ] Monitor OAuth logs

Your OAuth implementation is now **secure and production-ready**! 🎉 