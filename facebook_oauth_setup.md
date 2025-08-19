# Facebook OAuth Setup Guide

## Prerequisites
- Django backend running on `http://localhost:8000`
- Facebook Developer Account
- Facebook App created

## Step 1: Create Facebook App

1. Go to [Facebook Developers](https://developers.facebook.com/)
2. Create a new app or use existing one
3. Add "Facebook Login" product to your app
4. Configure OAuth settings

## Step 2: Configure Facebook App Settings

### Basic Settings
- **App ID**: Copy this for the test page
- **App Secret**: Keep this secure, use in Django settings

### Facebook Login Settings
- **Valid OAuth Redirect URIs**: 
  - `http://localhost:8000/facebook-callback`
  - `http://localhost:3000/facebook-callback` (if using separate frontend)
- **Client OAuth Login**: Enable
- **Web OAuth Login**: Enable
- **Enforce HTTPS**: Disable for local development

### App Domains
- Add `localhost` for local development

## Step 3: Update Django Settings

Add these to your Django `settings.py`:

```python
# Facebook OAuth Configuration
FACEBOOK_APP_ID = 'your_facebook_app_id'
FACEBOOK_APP_SECRET = 'your_facebook_app_secret'
FACEBOOK_OAUTH_REDIRECT_URI = 'http://localhost:8000/facebook-callback'
```

## Step 4: Update Test Page Configuration

In `facebook_login_test.html`, update these constants:

```javascript
const FB_APP_ID = 'your_actual_facebook_app_id';
const API_BASE_URL = 'http://localhost:8000'; // Your Django backend URL
```

## Step 5: Test the Integration

1. Open `facebook_login_test.html` in a web browser
2. Click "Continue with Facebook" button
3. Complete Facebook OAuth flow
4. Check the response section for results

## Step 6: Manual Testing

You can also test manually by:
1. Getting an authorization code from Facebook
2. Or using an access token directly
3. Entering it in the manual input fields
4. Clicking "Test Login"

## Troubleshooting

### Common Issues

1. **"Facebook SDK not loaded"**
   - Check if Facebook App ID is correct
   - Ensure internet connection
   - Check browser console for errors

2. **"Invalid OAuth credentials"**
   - Verify Facebook App ID and Secret in Django settings
   - Check if redirect URI matches exactly
   - Ensure Facebook app is in development mode

3. **CORS Issues**
   - Add your frontend domain to Django CORS settings
   - Or test from the same domain as your Django backend

4. **"App not configured for this domain"**
   - Add `localhost` to Facebook app domains
   - Check OAuth redirect URI settings

### Testing with Real Facebook Accounts

- Use your own Facebook account for testing
- Create test users in Facebook app settings
- Test with different permission scopes

## Security Notes

- Never commit Facebook App Secret to version control
- Use environment variables for sensitive data
- Enable HTTPS in production
- Validate all OAuth responses server-side
- Implement proper session management

## Next Steps

After successful testing:
1. Implement proper error handling
2. Add user profile creation/update logic
3. Implement JWT token refresh
4. Add logout functionality
5. Test with production Facebook app settings 