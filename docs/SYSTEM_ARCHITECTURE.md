Campix AI - System Architecture Document

 Table of Contents
1. [System Overview](#system-overview)
2. [Architecture Patterns](#architecture-patterns)
3. [Technology Stack](#technology-stack)
4. [Application Architecture](#application-architecture)
5. [Data Architecture](#data-architecture)
6. [Security Architecture](#security-architecture)
7. [Caching Strategy](#caching-strategy)
8. [API Architecture](#api-architecture)
9. [Integration Architecture](#integration-architecture)
10. [Deployment Architecture](#deployment-architecture)
11. [Performance & Scalability](#performance--scalability)
12. [Monitoring & Logging](#monitoring--logging)
13. [Data Flow Diagrams](#data-flow-diagrams)

 System Overview

Campix AI is a comprehensive Django REST API backend designed for managing user accounts, advertising campaigns, analytics, and AI automation. The system provides a unified platform for managing multi-platform advertising campaigns (Google Ads, Facebook Ads, TikTok Ads) with advanced analytics, AI-powered recommendations, and automated workflow management.

 Core Business Capabilities
- User Management: Authentication, authorization, and profile management
- Campaign Management: Multi-platform ad campaign lifecycle management
- Analytics & Reporting: Real-time performance metrics and insights
- AI Automation: Intelligent campaign optimization and workflow automation
- Ad Platform Integration: Seamless integration with major advertising platforms

 Architecture Patterns

 1. Layered Architecture
The system follows a traditional layered architecture pattern:

```
┌─────────────────────────────────────┐
│           Presentation Layer        │
│         (REST API Endpoints)       │
├─────────────────────────────────────┤
│           Business Logic Layer      │
│         (Services & Views)         │
├─────────────────────────────────────┤
│           Data Access Layer        │
│         (Models & Serializers)     │
├─────────────────────────────────────┤
│           Infrastructure Layer      │
│     (Database, Cache, External)    │
└─────────────────────────────────────┘
```

 2. Microservices-Ready Architecture
While currently monolithic, the system is designed with clear boundaries that can be easily separated into microservices:

- User Service: Authentication, profiles, permissions
- Campaign Service: Campaign management and optimization
- Analytics Service: Data processing and insights
- Integration Service: External platform connectivity
- Notification Service: Multi-channel communication

 3. Event-Driven Architecture
The system implements event-driven patterns for:
- User activity tracking
- Campaign performance monitoring
- Automated workflow triggers
- Real-time notifications

 Technology Stack

 Backend Framework
- Django 5.2: Core web framework
- Django REST Framework 3.14.0: API development
- Python 3.9+: Runtime environment

 Database & Storage
- PostgreSQL: Primary database (production)
- SQLite: Development database
- Redis 5.0.1: Caching and session storage
- Django Redis 5.4.0: Redis integration

 Authentication & Security
- JWT (SimpleJWT): Token-based authentication
- Django CORS Headers: Cross-origin resource sharing
- Django Filters: Advanced filtering capabilities
- OAuth Integration: Google and Facebook authentication

 Task Processing & Background Jobs
- Celery 5.3.4: Asynchronous task processing
- Django Celery Beat: Scheduled task management
- Redis: Message broker for Celery

 External Integrations
- Twilio: SMS verification services
- AWS SES: Email delivery (production)
- SMTP: Email delivery (development)

 Development & Quality
- Pytest: Testing framework
- Black: Code formatting
- Flake8: Code linting
- Django Debug Toolbar: Development debugging

 Application Architecture

 Django Apps Structure

```
apps/
├── accounts/           User authentication & management
├── core/              Core functionality & utilities
├── campaigns/          Campaign management
├── analytics/          Analytics & reporting
├── notifications/      Notification system
├── automation/         AI automation workflows
├── ad_accounts/        Ad platform account management
└── ad_services/        Ad platform integration services
```

 Key Application Components

 1. Accounts App (`apps/accounts/`)
Purpose: User authentication, authorization, and profile management

Key Models:
- `User`: Custom user model with extended fields
- `EmailVerification`: Email verification workflow
- `PhoneVerification`: SMS verification workflow
- `PasswordReset`: Password reset functionality

Security Features:
- UUID-based primary keys
- Email and phone verification
- OAuth integration (Google, Facebook)
- JWT token management

 2. Core App (`apps/core/`)
Purpose: Core system functionality and utilities

Key Models:
- `SearchHistory`: User search tracking
- `SystemSettings`: Configuration management
- `UserActivity`: Activity logging and analytics

Features:
- Search history tracking
- System configuration management
- User activity monitoring
- IP-based location detection

 3. Campaigns App (`apps/campaigns/`)
Purpose: Campaign lifecycle management

Key Models:
- `Campaign`: Main campaign entity
- `CampaignAd`: Individual ad management
- `CampaignPerformance`: Performance tracking
- `CampaignFilter`: Saved search filters

Features:
- Multi-platform campaign support
- Performance metrics calculation
- Budget management
- Geographic targeting

 4. Analytics App (`apps/analytics/`)
Purpose: Data analysis and reporting

Key Models:
- `AnalyticsDashboard`: User dashboard configuration
- `ROIConversion`: ROI tracking and analysis
- `TopPerformingCampaign`: Performance ranking
- `AIRecommendation`: AI-generated insights
- `AnalyticsReport`: Generated reports

Features:
- Customizable dashboards
- ROI analysis and tracking
- Performance ranking algorithms
- AI-powered recommendations
- Report generation and export

 5. Automation App (`apps/automation/`)
Purpose: AI-powered workflow automation

Key Models:
- `AutomationWorkflow`: Workflow configuration
- `AutomationRule`: Individual automation rules
- `AutomationExecution`: Execution tracking
- `AIPrediction`: AI predictions and forecasts

Features:
- Rule-based automation
- Workflow orchestration
- Performance monitoring

 6. Ad Accounts App (`apps/ad_accounts/`)
Purpose: Ad platform account management

Key Models:
- `AdPlatform`: Platform definitions
- `AdAccount`: User account credentials
- `AdAccountPermission`: Permission management
- `AdAccountSyncLog`: Synchronization tracking

Features:
- Multi-platform support
- Credential management
- Permission control
- Sync monitoring

 7. Ad Services App (`apps/ad_services/`)
Purpose: Ad platform integration and services

Key Models:
- `AdCampaign`: Platform campaign data
- `AdGroup`: Campaign group management
- `Ad`: Individual ad management
- `AdMetrics`: Performance metrics
- `AdServiceLog`: Service operation tracking

Features:
- Platform data synchronization
- Performance metrics collection
- Service operation logging
- Error handling and recovery

 8. Notifications App (`apps/notifications/`)
Purpose: Multi-channel notification system

Key Models:
- Notification templates and delivery
- User preference management
- Delivery tracking and analytics

 Data Architecture

 Database Design Principles

 1. UUID Primary Keys
All models use UUID primary keys for:
- Security (non-sequential IDs)
- Distributed system compatibility
- Database sharding readiness

 2. JSON Fields for Flexibility
Strategic use of JSON fields for:
- Platform-specific data storage
- Dynamic configuration
- Flexible metadata storage

 3. Audit Trail
Comprehensive tracking with:
- `created_at` and `updated_at` timestamps
- User activity logging
- Change history tracking

 4. Soft Deletes
Data preservation through:
- Status-based deletion
- Archive mechanisms
- Data retention policies

 Data Flow Architecture

```
External Platforms → Ad Services → Campaign Management → Analytics → AI Automation
     ↓                    ↓              ↓              ↓           ↓
  Data Sync         Data Processing   Business Logic   Insights   Actions
     ↓                    ↓              ↓              ↓           ↓
  Raw Data           Processed Data   Aggregated Data  Reports   Optimizations
```

 Security Architecture

 Authentication & Authorization

 1. JWT Token Management
- Access Token: 1-hour lifetime (configurable)
- Refresh Token: 7-day lifetime (configurable)
- Token Rotation: Automatic refresh token rotation
- Blacklisting: Token invalidation support

 2. Multi-Factor Authentication
- Email Verification: 6-digit codes with 60-second expiry
- Phone Verification: SMS verification via Twilio
- OAuth Integration: Google and Facebook authentication

 3. Permission System
- Object-Level Permissions: User ownership validation
- Role-Based Access: Platform-specific permissions
- Scope-Based Access: Granular permission control

 Data Security

 1. Encryption
- Field-Level Encryption: Sensitive data encryption
- Transport Security: HTTPS/TLS enforcement
- Database Encryption: At-rest data protection

 2. Input Validation
- Django ORM Protection: SQL injection prevention
- Input Sanitization: XSS protection
- File Upload Security: Malicious file prevention

 3. API Security
- Rate Limiting: Request throttling
- CORS Configuration: Cross-origin protection
- CSRF Protection: Cross-site request forgery prevention

 Security Best Practices

 1. Environment Configuration
- Secret Management: Environment variable usage
- Configuration Separation: Environment-specific settings
- Secure Defaults: Security-first configuration

 2. Logging & Monitoring
- Security Event Logging: Authentication attempts
- Audit Trail: User action tracking
- Error Handling: Secure error messages

 Caching Strategy

 Redis Caching Implementation

 1. Cache Layers

```
┌─────────────────────────────────────┐
│           Application Cache         │
│         (Django Redis)              │
├─────────────────────────────────────┤
│           Session Storage           │
│         (User Sessions)             │
├─────────────────────────────────────┤
│           Celery Broker             │
│         (Task Queue)                │
└─────────────────────────────────────┘
```

 2. Caching Strategies

Application-Level Caching:
- Query Result Caching: Database query results
- Object Caching: Model instance caching

Session Management:
- User Sessions: Authentication state
- Temporary Data: Form data, preferences
- Security Tokens: Verification codes

Task Queue Caching:
- Message Broker: Celery task distribution
- Result Backend: Task result storage
- Rate Limiting: Task execution throttling

 3. Cache Invalidation

Time-Based Expiry:
- Short-term Cache: 5-15 minutes (frequently changing data)
- Medium-term Cache: 1-24 hours (moderately changing data)
- Long-term Cache: 1-7 days (rarely changing data)

Event-Based Invalidation:
- Data Updates: Cache invalidation on model changes
- User Actions: Cache refresh on user interactions
- System Events: Cache clearing on system changes

 4. Cache Performance Optimization

Memory Management:
- LRU Eviction: Least recently used data removal
- Memory Limits: Configurable cache size limits
- Compression: Data compression for large objects

Network Optimization:
- Connection Pooling: Redis connection management
- Pipeline Operations: Batch Redis operations
- Local Caching: Application-level caching

 Caching Implementation Examples

 1. Model Caching
```python
Cache campaign data for 1 hour
@cache_result(timeout=3600)
def get_campaign_performance(campaign_id):
    return CampaignPerformance.objects.filter(campaign_id=campaign_id)

Cache user analytics for 30 minutes
@cache_result(timeout=1800)
def get_user_analytics(user_id):
    return UserActivity.objects.filter(user_id=user_id)
```

 2. API Response Caching
```python
Cache API responses
@cache_response(timeout=300)
def campaign_list_api(request):
    campaigns = Campaign.objects.filter(user=request.user)
    return Response(serializer.data)
```

 3. Session Data Caching
```python
Cache user preferences
@cache_session_data(timeout=1800)
def get_user_preferences(user_id):
    return UserPreferences.objects.get(user_id=user_id)
```

 API Architecture

 REST API Design

 1. API Endpoints Structure
```
/api/v1/
├── /auth/              Authentication endpoints
├── /users/             User management
├── /campaigns/         Campaign operations
├── /analytics/         Analytics and reporting
├── /automation/        AI automation
├── /ad-accounts/       Ad platform accounts
├── /ad-services/       Ad platform services
└── /notifications/     Notification system
```

 2. API Response Format
```json
{
  "success": true,
  "message": "Operation completed successfully",
  "data": {
    // Response data
  },
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total_count": 100
  }
}
```

 3. Error Handling
```json
{
  "success": false,
  "message": "Validation error occurred",
  "errors": {
    "field_name": ["Error description"]
  },
  "error_code": "VALIDATION_ERROR"
}
```

 API Security

 1. Authentication
- JWT Tokens: Bearer token authentication
- Token Refresh: Automatic token renewal
- Session Management: Secure session handling

 2. Authorization
- Permission Checks: Object-level permissions
- Role Validation: User role verification
- Scope Validation: API scope checking

 3. Rate Limiting
- Request Throttling: Per-user rate limits
- API Quotas: Usage-based limitations
- Burst Protection: Traffic spike protection

 Integration Architecture

 External Platform Integration

 1. Ad Platform APIs
- Google Ads API: Campaign management and metrics
- Facebook Ads API: Ad creation and optimization
- TikTok Ads API: Video advertising support

 2. Authentication Integration
- OAuth 2.0: Google and Facebook authentication
- API Key Management: Secure credential storage
- Token Refresh: Automatic token renewal

 3. Service Integration
- Email Services: AWS SES integration
- SMS Services: Twilio integration
- File Storage: Cloud storage integration

 Integration Patterns

 1. Adapter Pattern
- Platform Adapters: Platform-specific implementations
- Common Interface: Unified API across platforms
- Error Handling: Platform-specific error management

 2. Event-Driven Integration
- Webhook Support: Real-time data updates
- Event Streaming: Continuous data flow
- Async Processing: Non-blocking operations

 3. Data Synchronization
- Incremental Sync: Delta-based updates
- Full Sync: Complete data refresh
- Conflict Resolution: Data consistency management

 Deployment Architecture

 Environment Configuration

 1. Development Environment
- Local Database: SQLite for development
- Debug Mode: Enabled for development
- Local Services: Local Redis and Celery

 2. Staging Environment
- Staging Database: PostgreSQL with test data
- Production-like: Similar to production setup
- Testing Services: Full service integration

 3. Production Environment
- Production Database: PostgreSQL with replication
- Production Services: AWS SES, Twilio, Redis
- Load Balancing: Multiple application instances

 Infrastructure Components

 1. Web Application
- Django Application: WSGI/ASGI deployment
- Static Files: CDN or web server serving
- Media Files: Cloud storage integration

 2. Database Layer
- Primary Database: PostgreSQL master
- Read Replicas: Database read scaling
- Backup Strategy: Automated backup and recovery

 3. Caching Layer
- Redis Cluster: High availability caching
- Session Storage: Distributed session management
- Task Queue: Celery worker distribution

 4. External Services
- Email Service: AWS SES for production
- SMS Service: Twilio for verification
- File Storage: Cloud storage for media

 Performance & Scalability

 Performance Optimization

 1. Database Optimization
- Query Optimization: Efficient database queries
- Indexing Strategy: Strategic database indexing
- Connection Pooling: Database connection management

 2. Caching Optimization
- Multi-Level Caching: Application and database caching
- Cache Warming: Proactive cache population
- Cache Distribution: Distributed cache deployment

 3. API Optimization
- Response Compression: Gzip compression
- Pagination: Efficient data pagination
- Field Selection: Selective field retrieval

 Scalability Strategies

 1. Horizontal Scaling
- Load Balancing: Multiple application instances
- Database Sharding: Data distribution strategy
- Service Separation: Microservices architecture

 2. Vertical Scaling
- Resource Optimization: Memory and CPU optimization
- Database Tuning: Performance parameter tuning
- Application Profiling: Performance bottleneck identification

 3. Asynchronous Processing
- Background Tasks: Celery task processing
- Event Processing: Async event handling
- Batch Operations: Bulk data processing

 Monitoring & Logging

 Monitoring Strategy

 1. Application Monitoring
- Performance Metrics: Response time, throughput
- Error Tracking: Error rates and types
- User Experience: User interaction metrics

 2. Infrastructure Monitoring
- Server Metrics: CPU, memory, disk usage
- Database Performance: Query performance, connections
- Cache Performance: Hit rates, memory usage

 3. Business Metrics
- User Activity: Active users, engagement
- Campaign Performance: Success rates, ROI
- System Usage: Feature adoption, API usage

 Logging Strategy

 1. Log Levels
- DEBUG: Development and debugging information
- INFO: General application information
- WARNING: Potential issues and warnings
- ERROR: Error conditions and failures
- CRITICAL: Critical system failures

 2. Log Categories
- Application Logs: Business logic execution
- Security Logs: Authentication and authorization
- Performance Logs: Timing and resource usage
- Integration Logs: External service interactions

 3. Log Management
- Centralized Logging: Central log aggregation
- Log Rotation: Automated log file management
- Log Analysis: Log parsing and analysis tools

 Data Flow Diagrams

 User Authentication Flow

```
User → Login Request → JWT Authentication → User Validation → Token Generation
  ↓
Token Response → Client Storage → API Requests → Token Validation → Resource Access
```

 Campaign Management Flow

```
User → Campaign Creation → Validation → Database Storage → Platform Sync → Status Update
  ↓
Performance Monitoring → Metrics Collection → Analytics Processing → AI Recommendations
```

 Data Synchronization Flow

```
External Platform → API Call → Data Validation → Database Update → Cache Invalidation
  ↓
Event Trigger → Notification → User Update → Dashboard Refresh
```
