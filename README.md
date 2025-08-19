# Campix AI - User Portal & Campaign Management API

A comprehensive Django REST API backend for managing user accounts, advertising campaigns, analytics, and AI automation.

## 🚀 Features

### Authentication & User Management
- **Email Registration & Verification** - 6-digit code with 60-second expiry
- **Phone Verification** - SMS verification via Twilio
- **OAuth Integration** - Google and Facebook login
- **Password Management** - Forgot password and reset functionality
- **Profile Management** - Profile pictures, names, and settings

### Core Functionality
- **Search System** - Advanced search with history tracking
- **User Activity Tracking** - Comprehensive activity logging
- **Token Balance System** - Credit/token management
- **Country Detection** - IP-based location detection

### Campaign Management
- **Multi-Platform Support** - Google Ads, Facebook Ads, TikTok Ads
- **Campaign CRUD** - Full campaign lifecycle management
- **Ad Management** - Multiple ad types and creative assets
- **Performance Tracking** - Real-time metrics and analytics
- **Advanced Filtering** - Saved filters and search capabilities

### Analytics & Reporting
- **Dashboard** - Customizable analytics dashboard
- **ROI Conversion Tracking** - Performance and conversion analytics
- **Top Performing Campaigns** - Ranking and performance analysis
- **AI Recommendations** - Intelligent campaign optimization suggestions
- **Date Range Filtering** - Flexible time-based analysis
- **Export Capabilities** - Data export in multiple formats

### AI Automation
- **Workflow Automation** - Custom automation workflows
- **Rule-Based Automation** - Conditional automation rules
- **AI Training Data** - Machine learning data management
- **Predictions** - AI-powered forecasting and insights
- **Performance Monitoring** - Automation execution tracking

### Notifications
- **Multi-Channel Notifications** - Email, push, and in-app
- **Smart Preferences** - User-configurable notification settings
- **Template System** - Reusable notification templates
- **Delivery Tracking** - Comprehensive delivery analytics

## 🏗️ Project Structure

```
campix/
├── apps/                          # Django applications
│   ├── accounts/                  # User authentication & management
│   ├── core/                      # Core functionality & search
│   ├── campaigns/                 # Campaign management
│   ├── analytics/                 # Analytics & reporting
│   ├── notifications/             # Notification system
│   └── automation/                # AI automation
├── config/                        # Environment configurations
├── utils/                         # Utility functions & mixins
├── static/                        # Static files
├── media/                         # User uploads
├── templates/                     # HTML templates
├── requirements/                  # Python dependencies
├── docs/                          # Documentation
└── tests/                         # Test suites
```

## 🛠️ Technology Stack

- **Backend**: Django 5.2 + Django REST Framework
- **Authentication**: JWT tokens with refresh
- **Database**: PostgreSQL (production), SQLite (development)
- **Email**: AWS SES (production), SMTP (development)
- **SMS**: Twilio
- **OAuth**: Google & Facebook
- **Caching**: Redis
- **Task Queue**: Celery
- **Documentation**: Swagger/OpenAPI
- **Testing**: pytest

## 📋 Requirements

- Python 3.9+
- Django 5.2+
- PostgreSQL (recommended for production)
- Redis (for caching and Celery)
- Node.js (for frontend build tools)

## 🚀 Quick Start

### 1. Clone the repository
```bash
git clone <repository-url>
cd api-campix-ai
```

### 2. Create virtual environment
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements/local.txt
```

### 4. Set up environment variables
```bash
cp .env.example .env
# Edit .env with your configuration
```

### 5. Run migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create superuser
```bash
python manage.py createsuperuser
```

### 7. Run the development server
```bash
python manage.py runserver
```

## 🔧 Configuration

### Environment Variables
```bash
# Django
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/campix

# Email (AWS SES)
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key
AWS_SES_REGION_NAME=us-east-1

# SMS (Twilio)
TWILIO_ACCOUNT_SID=your-account-sid
TWILIO_AUTH_TOKEN=your-auth-token
TWILIO_PHONE_NUMBER=your-twilio-number

# OAuth
GOOGLE_OAUTH2_CLIENT_ID=your-google-client-id
GOOGLE_OAUTH2_CLIENT_SECRET=your-google-client-secret
FACEBOOK_APP_ID=your-facebook-app-id
FACEBOOK_APP_SECRET=your-facebook-app-secret

# Redis
REDIS_URL=redis://localhost:6379/0
```

## 📚 API Documentation

Once the server is running, you can access the API documentation at:

- **Swagger UI**: http://localhost:8000/swagger/
- **ReDoc**: http://localhost:8000/redoc/

## 🧪 Testing

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_accounts.py

# Run with coverage
pytest --cov=apps --cov-report=html
```

## 🚀 Deployment

### Production Requirements
```bash
pip install -r requirements/production.txt
```

### Environment Setup
1. Set `DEBUG=False`
2. Configure production database
3. Set up AWS SES for email
4. Configure Redis for caching
5. Set up Celery for background tasks
6. Configure static file serving

### Docker Deployment
```bash
docker-compose up -d
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

For support and questions:
- Email: support@campix.ai
- Documentation: [docs.campix.ai](https://docs.campix.ai)
- Issues: [GitHub Issues](https://github.com/campix-ai/api/issues)

## 🔮 Roadmap

- [ ] Google Ads API integration
- [ ] Facebook Ads API integration
- [ ] TikTok Ads API integration
- [ ] Advanced AI recommendations
- [ ] Real-time analytics dashboard
- [ ] Mobile app API endpoints
- [ ] Webhook system
- [ ] Advanced reporting engine
