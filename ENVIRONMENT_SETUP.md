# Environment Variables Setup

This project uses environment variables for all sensitive and dynamic configuration. Follow these steps to set up your environment:

## 1. Create Your .env File

Copy the example environment file and customize it with your actual values:

```bash
cp env.example .env
```

## 2. Configure Your .env File

Edit the `.env` file with your actual configuration values:

### Django Settings
```bash
SECRET_KEY=your-actual-secret-key-here
DEBUG=True  # Set to False in production
ALLOWED_HOSTS=localhost,127.0.0.1,yourdomain.com
```

### Database (Optional - defaults to SQLite)
```bash
DATABASE_URL=postgresql://user:password@localhost:5432/dbname
```

### Email Configuration
```bash
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-actual-email@gmail.com
EMAIL_HOST_PASSWORD=your-actual-app-password
```

### Twilio Configuration
```bash
TWILIO_ACCOUNT_SID=your-actual-twilio-account-sid
TWILIO_AUTH_TOKEN=your-actual-twilio-auth-token
TWILIO_PHONE_NUMBER=your-actual-twilio-phone-number
```

### OAuth Configuration
```bash
GOOGLE_OAUTH2_CLIENT_ID=your-actual-google-client-id
GOOGLE_OAUTH2_CLIENT_SECRET=your-actual-google-client-secret
FACEBOOK_APP_ID=your-actual-facebook-app-id
FACEBOOK_APP_SECRET=your-actual-facebook-app-secret
```

### API Keys
```bash
IP_GEOLOCATION_API_KEY=your-actual-ip-api-key
```

### CORS Settings
```bash
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000,https://yourdomain.com
```

### JWT Settings
```bash
JWT_ACCESS_TOKEN_LIFETIME_HOURS=1
JWT_REFRESH_TOKEN_LIFETIME_DAYS=7
JWT_ROTATE_REFRESH_TOKENS=True
JWT_BLACKLIST_AFTER_ROTATION=True
```

### REST Framework
```bash
REST_FRAMEWORK_PAGE_SIZE=20
```

## 3. Security Best Practices

- **Never commit your `.env` file** to version control
- **Use strong, unique secret keys** for production
- **Rotate API keys and secrets** regularly
- **Use environment-specific configurations** for different deployment stages
- **Limit access** to production environment files

## 4. Production Deployment

For production, consider using:

- **AWS Parameter Store** or **Secrets Manager**
- **Docker secrets**
- **Kubernetes secrets**
- **Environment variables** set by your deployment platform

## 5. Testing the Configuration

After setting up your `.env` file, test that Django can read the configuration:

```bash
python manage.py check
```

## 6. Troubleshooting

If you encounter issues:

1. **Check file permissions** - ensure `.env` is readable
2. **Verify variable names** - they must match exactly
3. **Check for typos** - environment variable names are case-sensitive
4. **Restart your application** after making changes

## 7. Example .env File Structure

```bash
# Django Settings
SECRET_KEY=your-super-secret-key-here
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/production_db

# Email
EMAIL_HOST=smtp.yourprovider.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=noreply@yourdomain.com
EMAIL_HOST_PASSWORD=your-email-password

# Add other configurations as needed...
```

Remember to update your `.gitignore` file to exclude the `.env` file from version control! 