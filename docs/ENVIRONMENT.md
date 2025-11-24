# Environment Configuration

This document describes the environment variables used by the TaskFlow API.

## Required Environment Variables

Copy the following to your `.env` file and update the values as needed:

```env
# TaskFlow API Environment Configuration

# Project Settings
PROJECT_NAME=TaskFlow API
VERSION=1.0.0
API_PREFIX=/api
DEBUG=true
ENVIRONMENT=development

# Database Configuration
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/taskflow_db
DB_ECHO_LOG=false
DB_POOL_SIZE=20
DB_MAX_OVERFLOW=0

# Redis Configuration
REDIS_URL=redis://localhost:6379/0
REDIS_CACHE_TTL=300

# Security Settings (IMPORTANT: Change SECRET_KEY in production!)
SECRET_KEY=your-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# CORS Configuration
CORS_ORIGINS=["http://localhost:3000","http://localhost:8000"]
CORS_ALLOW_CREDENTIALS=true
CORS_ALLOW_METHODS=["*"]
CORS_ALLOW_HEADERS=["*"]

# Rate Limiting
RATE_LIMIT_ENABLED=true
RATE_LIMIT_REQUESTS_PER_MINUTE=60
RATE_LIMIT_AUTH_REQUESTS_PER_MINUTE=5

# Celery Configuration
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2

# File Upload Settings
MAX_FILE_SIZE=10485760  # 10MB in bytes
ALLOWED_FILE_EXTENSIONS=[".pdf",".doc",".docx",".txt",".jpg",".png",".gif"]
UPLOAD_DIR=uploads

# Email Configuration (Optional)
SMTP_HOST=
SMTP_PORT=587
SMTP_USERNAME=
SMTP_PASSWORD=
SMTP_USE_TLS=true

# Logging Configuration
LOG_LEVEL=INFO
LOG_FORMAT=json

# Pagination Settings
DEFAULT_PAGE_SIZE=20
MAX_PAGE_SIZE=100
```

## Environment Variable Descriptions

### Project Settings
- `PROJECT_NAME`: The name of the application
- `VERSION`: Current version of the API
- `API_PREFIX`: URL prefix for all API routes (default: `/api`)
- `DEBUG`: Enable debug mode (set to `false` in production)
- `ENVIRONMENT`: Current environment (development, staging, production)

### Database Configuration
- `DATABASE_URL`: PostgreSQL connection string with asyncpg driver
- `DB_ECHO_LOG`: Enable SQLAlchemy query logging (set to `false` in production)
- `DB_POOL_SIZE`: Connection pool size
- `DB_MAX_OVERFLOW`: Maximum overflow connections

### Redis Configuration
- `REDIS_URL`: Redis connection string
- `REDIS_CACHE_TTL`: Default cache TTL in seconds

### Security Settings
- `SECRET_KEY`: JWT secret key (MUST be changed in production)
- `ALGORITHM`: JWT algorithm (default: HS256)
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Access token expiration time
- `REFRESH_TOKEN_EXPIRE_DAYS`: Refresh token expiration time

### CORS Configuration
- `CORS_ORIGINS`: Allowed origins for CORS
- `CORS_ALLOW_CREDENTIALS`: Allow credentials in CORS requests
- `CORS_ALLOW_METHODS`: Allowed HTTP methods
- `CORS_ALLOW_HEADERS`: Allowed headers

### Rate Limiting
- `RATE_LIMIT_ENABLED`: Enable/disable rate limiting
- `RATE_LIMIT_REQUESTS_PER_MINUTE`: General rate limit
- `RATE_LIMIT_AUTH_REQUESTS_PER_MINUTE`: Rate limit for auth endpoints

### Celery Configuration
- `CELERY_BROKER_URL`: Celery message broker URL
- `CELERY_RESULT_BACKEND`: Celery result backend URL

### File Upload Settings
- `MAX_FILE_SIZE`: Maximum file size in bytes
- `ALLOWED_FILE_EXTENSIONS`: List of allowed file extensions
- `UPLOAD_DIR`: Directory for uploaded files

### Email Configuration
- `SMTP_HOST`: SMTP server host
- `SMTP_PORT`: SMTP server port
- `SMTP_USERNAME`: SMTP username
- `SMTP_PASSWORD`: SMTP password
- `SMTP_USE_TLS`: Use TLS for SMTP

### Logging Configuration
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)
- `LOG_FORMAT`: Log format (json or text)

### Pagination Settings
- `DEFAULT_PAGE_SIZE`: Default number of items per page
- `MAX_PAGE_SIZE`: Maximum allowed page size

## Production Considerations

1. **SECRET_KEY**: Generate a secure random key using:
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

2. **DEBUG**: Always set to `false` in production

3. **DATABASE_URL**: Use a production PostgreSQL instance

4. **REDIS_URL**: Use a production Redis instance

5. **CORS_ORIGINS**: Restrict to your actual frontend domains

6. **Rate Limiting**: Adjust based on your application needs

7. **File Upload**: Consider using cloud storage for production

8. **Email**: Configure proper SMTP settings for notifications
