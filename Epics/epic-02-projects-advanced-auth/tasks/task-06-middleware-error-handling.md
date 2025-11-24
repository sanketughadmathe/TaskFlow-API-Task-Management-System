# Task 06: Middleware & Error Handling

**Epic:** Projects & Advanced Auth
**Timeline:** Days 12-14
**Estimated Effort:** 24 hours

## Description
Implement comprehensive middleware for error handling, logging, and activity tracking. Create a robust system for managing exceptions, structured logging, and audit trails.

## Acceptance Criteria

### Day 12: Global Error Handling
- [ ] Implement `shared/middleware/error_handler.py`:
  - [ ] Global exception handler for FastAPI
  - [ ] Custom exception classes with proper HTTP status codes
  - [ ] Structured error responses with consistent format
  - [ ] Error logging with context information
- [ ] Create custom exception classes:
  - [ ] `NotFoundError` (404)
  - [ ] `UnauthorizedError` (401)
  - [ ] `ForbiddenError` (403)
  - [ ] `ConflictError` (409)
  - [ ] `ValidationError` (422)
  - [ ] `InternalServerError` (500)
- [ ] Implement error response standardization

### Day 13: Logging Middleware & Configuration
- [ ] Implement `shared/middleware/logging_middleware.py`:
  - [ ] Request/response logging with correlation IDs
  - [ ] Execution time tracking
  - [ ] User context logging (authenticated requests)
  - [ ] Request size and response size tracking
- [ ] Create `shared/utils/logging_config.py`:
  - [ ] Structured logging configuration (JSON format)
  - [ ] Log rotation setup
  - [ ] Different log levels for different environments
  - [ ] Integration with external logging services
- [ ] Set up correlation ID tracking across requests

### Day 14: Activity Logs & Audit Trail
- [ ] Create Activity Logs model and migration:
  - [ ] Activity log table with comprehensive fields
  - [ ] Indexes for efficient querying
- [ ] Implement `shared/services/activity_service.py`:
  - [ ] Activity logging service
  - [ ] Audit trail for CRUD operations
  - [ ] User action tracking
  - [ ] IP address and user agent logging
- [ ] Add activity logging to all major operations:
  - [ ] User authentication events
  - [ ] Task CRUD operations
  - [ ] Project CRUD operations
  - [ ] User management actions

## Technical Requirements

### Custom Exception Classes
```python
class TaskFlowException(Exception):
    """Base exception for TaskFlow API"""
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)

class NotFoundError(TaskFlowException):
    def __init__(self, resource: str, identifier: str):
        message = f"{resource} with id '{identifier}' not found"
        super().__init__(message, 404)

class UnauthorizedError(TaskFlowException):
    def __init__(self, message: str = "Authentication required"):
        super().__init__(message, 401)

class ForbiddenError(TaskFlowException):
    def __init__(self, message: str = "Insufficient permissions"):
        super().__init__(message, 403)
```

### Error Response Format
```json
{
  "error": {
    "code": "RESOURCE_NOT_FOUND",
    "message": "Task with id 'uuid' not found",
    "details": {
      "resource": "task",
      "identifier": "uuid"
    },
    "timestamp": "2024-01-01T00:00:00Z",
    "correlation_id": "req-uuid"
  }
}
```

### Activity Log Model
```python
class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id: UUID (primary key)
    user_id: UUID (foreign key, nullable)
    action: str (created, updated, deleted, viewed, login, logout)
    resource_type: str (task, project, user, auth)
    resource_id: UUID (nullable)
    details: dict (JSONB - additional context)
    ip_address: str (nullable)
    user_agent: str (nullable)
    correlation_id: str (request correlation ID)
    timestamp: datetime

    # Relationships
    user: User
```

### Logging Configuration
```python
LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "json": {
            "class": "pythonjsonlogger.jsonlogger.JsonFormatter",
            "format": "%(asctime)s %(name)s %(levelname)s %(message)s"
        }
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "json",
            "level": "INFO"
        },
        "file": {
            "class": "logging.handlers.RotatingFileHandler",
            "filename": "logs/taskflow.log",
            "maxBytes": 10485760,  # 10MB
            "backupCount": 5,
            "formatter": "json",
            "level": "DEBUG"
        }
    },
    "root": {
        "level": "INFO",
        "handlers": ["console", "file"]
    }
}
```

### Middleware Implementation
```python
@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    correlation_id = str(uuid4())
    request.state.correlation_id = correlation_id

    start_time = time.time()

    # Log request
    logger.info(
        "Request started",
        extra={
            "correlation_id": correlation_id,
            "method": request.method,
            "url": str(request.url),
            "user_agent": request.headers.get("user-agent"),
            "ip_address": request.client.host
        }
    )

    response = await call_next(request)

    # Log response
    process_time = time.time() - start_time
    logger.info(
        "Request completed",
        extra={
            "correlation_id": correlation_id,
            "status_code": response.status_code,
            "process_time": process_time
        }
    )

    response.headers["X-Correlation-ID"] = correlation_id
    return response
```

## Definition of Done
- [ ] Global error handler implemented and working
- [ ] Custom exception classes created
- [ ] Structured error responses standardized
- [ ] Logging middleware capturing all requests
- [ ] Structured logging configuration set up
- [ ] Activity log model and migration created
- [ ] Activity logging service implemented
- [ ] Audit trail for all major operations
- [ ] Correlation ID tracking working
- [ ] Log rotation configured
- [ ] Unit tests for middleware components

## Files to Create
- `shared/middleware/error_handler.py`
- `shared/middleware/logging_middleware.py`
- `shared/middleware/__init__.py`
- `shared/utils/logging_config.py`
- `shared/exceptions.py`
- `shared/services/activity_service.py`
- `features/activity/core/models.py`
- `features/activity/core/schemas.py`
- `alembic/versions/006_create_activity_logs_table.py`

## Testing
- [ ] Test global error handler with different exception types
- [ ] Test custom exception classes
- [ ] Test error response format consistency
- [ ] Test logging middleware with various requests
- [ ] Test correlation ID generation and tracking
- [ ] Test activity logging for different operations
- [ ] Test log rotation functionality
- [ ] Test structured logging format

## Error Scenarios to Handle
- [ ] Database connection errors
- [ ] Invalid JSON in request body
- [ ] Missing required headers
- [ ] Authentication token errors
- [ ] Permission denied scenarios
- [ ] Resource not found cases
- [ ] Validation errors
- [ ] Internal server errors
- [ ] Rate limiting exceeded

## Logging Requirements
- [ ] All HTTP requests and responses
- [ ] Authentication events (login, logout, token refresh)
- [ ] CRUD operations on all resources
- [ ] Error occurrences with stack traces
- [ ] Performance metrics (response times)
- [ ] User actions for audit compliance
- [ ] System health metrics

## Activity Logging Events
```python
ACTIVITY_EVENTS = {
    # Authentication
    "user.login": "User logged in",
    "user.logout": "User logged out",
    "user.token_refresh": "User refreshed token",

    # Tasks
    "task.created": "Task created",
    "task.updated": "Task updated",
    "task.deleted": "Task deleted",
    "task.assigned": "Task assigned to user",

    # Projects
    "project.created": "Project created",
    "project.updated": "Project updated",
    "project.deleted": "Project deleted",
    "project.member_added": "Member added to project",

    # Users
    "user.created": "User account created",
    "user.updated": "User profile updated",
    "user.deactivated": "User account deactivated"
}
```

## Performance Considerations
- [ ] Efficient database indexes on activity logs
- [ ] Async logging to avoid blocking requests
- [ ] Log level configuration for different environments
- [ ] Log aggregation for production systems
- [ ] Monitoring and alerting on error rates

## Security Considerations
- [ ] Sanitize sensitive data in logs
- [ ] Secure log file permissions
- [ ] Log tampering prevention
- [ ] Audit log retention policies
- [ ] Compliance with data protection regulations
