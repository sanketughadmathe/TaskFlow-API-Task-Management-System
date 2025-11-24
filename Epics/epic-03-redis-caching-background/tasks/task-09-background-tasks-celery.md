# Task 09: Background Tasks & Celery

**Epic:** Redis, Caching & Background Tasks
**Timeline:** Days 19-21
**Estimated Effort:** 24 hours

## Description
Set up Celery for background task processing, implement email notification system, create cleanup tasks, and establish periodic task scheduling with Celery Beat.

## Acceptance Criteria

### Day 19: Celery Setup & Configuration
- [ ] Set up Celery configuration in `shared/celery_app.py`:
  - [ ] Celery app initialization with Redis broker
  - [ ] Task routing and queue configuration
  - [ ] Result backend configuration
  - [ ] Worker configuration and monitoring
- [ ] Create task modules structure:
  - [ ] `shared/tasks/email_tasks.py` - email notifications
  - [ ] `shared/tasks/cleanup_tasks.py` - data cleanup jobs
  - [ ] `shared/tasks/analytics_tasks.py` - analytics processing
- [ ] Set up Celery worker and beat services in Docker
- [ ] Configure task serialization and error handling

### Day 20: Email Notification System
- [ ] Implement email notification system:
  - [ ] SMTP configuration and connection
  - [ ] Email template system (HTML and text)
  - [ ] Task assignment notifications
  - [ ] Task due date reminders
  - [ ] Project update notifications
  - [ ] Welcome email for new users
- [ ] Create email templates:
  - [ ] Task assignment template
  - [ ] Due date reminder template
  - [ ] Project invitation template
  - [ ] Password reset template
- [ ] Integrate email tasks with API endpoints:
  - [ ] Trigger emails on task assignment
  - [ ] Send reminders for due tasks
  - [ ] Notify on project updates

### Day 21: Background Tasks & Periodic Jobs
- [ ] Add FastAPI BackgroundTasks for lightweight operations:
  - [ ] Activity log creation
  - [ ] Cache invalidation
  - [ ] File cleanup
  - [ ] Statistics updates
- [ ] Create Celery beat schedule for periodic tasks:
  - [ ] Daily cleanup of old logs
  - [ ] Weekly project status reports
  - [ ] Daily due date reminders
  - [ ] Monthly analytics reports
- [ ] Implement task monitoring and error handling:
  - [ ] Task retry logic with exponential backoff
  - [ ] Dead letter queue for failed tasks
  - [ ] Task monitoring dashboard data
  - [ ] Error notification system

## Technical Requirements

### Celery Configuration
```python
# shared/celery_app.py
from celery import Celery
from shared.config import settings

celery_app = Celery(
    "taskflow",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=[
        "shared.tasks.email_tasks",
        "shared.tasks.cleanup_tasks",
        "shared.tasks.analytics_tasks"
    ]
)

# Celery configuration
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes
    task_soft_time_limit=25 * 60,  # 25 minutes
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
)

# Task routing
celery_app.conf.task_routes = {
    "shared.tasks.email_tasks.*": {"queue": "email"},
    "shared.tasks.cleanup_tasks.*": {"queue": "cleanup"},
    "shared.tasks.analytics_tasks.*": {"queue": "analytics"},
}
```

### Email Tasks Implementation
```python
# shared/tasks/email_tasks.py
from celery import current_task
from shared.celery_app import celery_app
from shared.services.email_service import EmailService
from shared.utils.templates import render_email_template

@celery_app.task(bind=True, max_retries=3)
def send_task_assignment_email(
    self,
    assignee_email: str,
    assignee_name: str,
    task_title: str,
    task_id: str,
    assigner_name: str
):
    try:
        email_service = EmailService()

        # Render email template
        html_content = render_email_template(
            "task_assignment.html",
            {
                "assignee_name": assignee_name,
                "task_title": task_title,
                "task_id": task_id,
                "assigner_name": assigner_name,
                "task_url": f"{settings.FRONTEND_URL}/tasks/{task_id}"
            }
        )

        # Send email
        await email_service.send_email(
            to_email=assignee_email,
            subject=f"New Task Assigned: {task_title}",
            html_content=html_content
        )

    except Exception as exc:
        # Retry with exponential backoff
        raise self.retry(exc=exc, countdown=60 * (2 ** self.request.retries))

@celery_app.task(bind=True)
def send_due_date_reminders(self):
    """Send reminders for tasks due within 24 hours"""
    try:
        from features.tasks.core.services import TaskService

        task_service = TaskService()
        due_tasks = await task_service.get_tasks_due_within_hours(24)

        for task in due_tasks:
            if task.assignee and task.assignee.email:
                send_due_date_reminder_email.delay(
                    task.assignee.email,
                    task.assignee.username,
                    task.title,
                    task.id,
                    task.due_date.isoformat()
                )

    except Exception as exc:
        current_task.retry(exc=exc, countdown=300)  # Retry in 5 minutes
```

### Cleanup Tasks
```python
# shared/tasks/cleanup_tasks.py
from datetime import datetime, timedelta
from shared.celery_app import celery_app

@celery_app.task
def cleanup_old_activity_logs():
    """Remove activity logs older than 90 days"""
    try:
        from features.activity.core.services import ActivityService

        cutoff_date = datetime.utcnow() - timedelta(days=90)
        activity_service = ActivityService()

        deleted_count = await activity_service.delete_logs_before(cutoff_date)

        return {
            "task": "cleanup_old_activity_logs",
            "deleted_count": deleted_count,
            "cutoff_date": cutoff_date.isoformat()
        }

    except Exception as exc:
        raise exc

@celery_app.task
def cleanup_orphaned_files():
    """Remove orphaned attachment files"""
    try:
        from shared.services.file_service import FileService

        file_service = FileService()
        orphaned_files = await file_service.find_orphaned_files()

        deleted_count = 0
        for file_path in orphaned_files:
            if await file_service.delete_file(file_path):
                deleted_count += 1

        return {
            "task": "cleanup_orphaned_files",
            "deleted_count": deleted_count,
            "total_orphaned": len(orphaned_files)
        }

    except Exception as exc:
        raise exc
```

### Celery Beat Schedule
```python
# shared/celery_app.py (continued)
from celery.schedules import crontab

celery_app.conf.beat_schedule = {
    # Daily cleanup at 2 AM UTC
    "cleanup-old-logs": {
        "task": "shared.tasks.cleanup_tasks.cleanup_old_activity_logs",
        "schedule": crontab(hour=2, minute=0),
    },

    # Daily due date reminders at 9 AM UTC
    "due-date-reminders": {
        "task": "shared.tasks.email_tasks.send_due_date_reminders",
        "schedule": crontab(hour=9, minute=0),
    },

    # Weekly project status reports on Monday at 10 AM UTC
    "weekly-project-reports": {
        "task": "shared.tasks.analytics_tasks.generate_weekly_reports",
        "schedule": crontab(hour=10, minute=0, day_of_week=1),
    },

    # Cleanup orphaned files every 6 hours
    "cleanup-orphaned-files": {
        "task": "shared.tasks.cleanup_tasks.cleanup_orphaned_files",
        "schedule": crontab(minute=0, hour="*/6"),
    },

    # Cache warming every hour
    "warm-cache": {
        "task": "shared.tasks.cache_tasks.warm_frequently_accessed_data",
        "schedule": crontab(minute=0),
    },
}
```

### Email Service Implementation
```python
# shared/services/email_service.py
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from shared.config import settings

class EmailService:
    def __init__(self):
        self.smtp_server = settings.SMTP_SERVER
        self.smtp_port = settings.SMTP_PORT
        self.smtp_username = settings.SMTP_USERNAME
        self.smtp_password = settings.SMTP_PASSWORD
        self.from_email = settings.FROM_EMAIL

    async def send_email(
        self,
        to_email: str,
        subject: str,
        html_content: str,
        text_content: str = None
    ):
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = self.from_email
        msg["To"] = to_email

        # Add text version if provided
        if text_content:
            text_part = MIMEText(text_content, "plain")
            msg.attach(text_part)

        # Add HTML version
        html_part = MIMEText(html_content, "html")
        msg.attach(html_part)

        # Send email
        with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
            server.starttls()
            server.login(self.smtp_username, self.smtp_password)
            server.send_message(msg)
```

### Docker Configuration
```yaml
# docker-compose.yml (additions)
services:
  celery-worker:
    build: .
    command: celery -A shared.celery_app worker --loglevel=info --queues=email,cleanup,analytics
    volumes:
      - .:/app
    depends_on:
      - redis
      - postgres
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - REDIS_URL=${REDIS_URL}
      - SMTP_SERVER=${SMTP_SERVER}
      - SMTP_USERNAME=${SMTP_USERNAME}
      - SMTP_PASSWORD=${SMTP_PASSWORD}

  celery-beat:
    build: .
    command: celery -A shared.celery_app beat --loglevel=info
    volumes:
      - .:/app
    depends_on:
      - redis
      - postgres
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - REDIS_URL=${REDIS_URL}

  celery-flower:
    build: .
    command: celery -A shared.celery_app flower --port=5555
    ports:
      - "5555:5555"
    depends_on:
      - redis
    environment:
      - REDIS_URL=${REDIS_URL}
```

## Definition of Done
- [ ] Celery app configured and running
- [ ] Email notification system working
- [ ] Background task processing functional
- [ ] Periodic tasks scheduled and running
- [ ] Task monitoring and error handling implemented
- [ ] Email templates created and tested
- [ ] Cleanup tasks removing old data
- [ ] Docker services for Celery workers and beat
- [ ] Unit tests for background tasks
- [ ] Integration tests for email notifications

## Files to Create
- `shared/celery_app.py`
- `shared/tasks/email_tasks.py`
- `shared/tasks/cleanup_tasks.py`
- `shared/tasks/analytics_tasks.py`
- `shared/tasks/cache_tasks.py`
- `shared/services/email_service.py`
- `shared/utils/templates.py`
- `templates/emails/task_assignment.html`
- `templates/emails/due_date_reminder.html`
- `templates/emails/project_invitation.html`

## Testing
- [ ] Test Celery task execution
- [ ] Test email sending functionality
- [ ] Test periodic task scheduling
- [ ] Test task retry logic
- [ ] Test error handling in tasks
- [ ] Test email template rendering
- [ ] Test cleanup task effectiveness
- [ ] Test task monitoring and logging

## Email Templates to Create
- [ ] Task assignment notification
- [ ] Due date reminder
- [ ] Project invitation
- [ ] Welcome email for new users
- [ ] Password reset email
- [ ] Weekly project status report
- [ ] Task completion notification

## Monitoring and Observability
- [ ] Task execution metrics
- [ ] Email delivery success rates
- [ ] Queue length monitoring
- [ ] Worker health checks
- [ ] Failed task alerting
- [ ] Performance metrics for background tasks

## Error Handling
- [ ] Task retry with exponential backoff
- [ ] Dead letter queue for failed tasks
- [ ] Email delivery failure handling
- [ ] Database connection error handling
- [ ] SMTP server error handling
- [ ] Task timeout handling

## Performance Considerations
- [ ] Queue optimization for different task types
- [ ] Worker scaling based on queue length
- [ ] Email batching for bulk operations
- [ ] Database connection pooling in tasks
- [ ] Memory usage optimization in long-running tasks
