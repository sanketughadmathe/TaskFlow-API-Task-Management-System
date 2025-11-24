# Task 16: Docker & CI/CD Setup

**Epic:** Deployment & Documentation
**Timeline:** Days 36-37
**Estimated Effort:** 16 hours

## Description
Optimize Docker configuration with multi-stage builds and set up comprehensive CI/CD pipelines for automated testing, linting, and deployment.

## Acceptance Criteria

### Day 36: Docker Optimization
- [ ] Optimize Dockerfile with multi-stage build:
  - [ ] Build stage for installing dependencies
  - [ ] Runtime stage with minimal image size
  - [ ] Security scanning integration
  - [ ] Non-root user configuration
- [ ] Complete `docker-compose.yml` for production:
  - [ ] App service with health checks
  - [ ] PostgreSQL service with persistent volumes
  - [ ] Redis service for caching
  - [ ] Celery worker service
  - [ ] Celery beat service for scheduled tasks
  - [ ] Nginx service for reverse proxy (optional)
- [ ] Create production Docker Compose override:
  - [ ] `docker-compose.prod.yml`
  - [ ] Environment-specific configurations
  - [ ] Resource limits and constraints

### Day 37: CI/CD Pipeline Setup
- [ ] Create `.github/workflows/ci.yml`:
  - [ ] Code quality checks (black, isort, flake8)
  - [ ] Type checking with mypy
  - [ ] Security scanning with bandit
  - [ ] Run unit and integration tests
  - [ ] Generate coverage reports
  - [ ] Upload coverage to Codecov
- [ ] Create `.github/workflows/deploy.yml`:
  - [ ] Build and push Docker image
  - [ ] Deploy to staging on main branch
  - [ ] Deploy to production on release tags
  - [ ] Rollback mechanism
- [ ] Set up GitHub repository secrets:
  - [ ] Docker registry credentials
  - [ ] Deployment platform API keys
  - [ ] Environment variables for production

## Technical Requirements

### Multi-stage Dockerfile
```dockerfile
# Build stage
FROM python:3.11-slim as builder
WORKDIR /app
COPY pyproject.toml ./
RUN pip install --no-cache-dir -e .

# Runtime stage
FROM python:3.11-slim
RUN adduser --disabled-password --gecos '' appuser
WORKDIR /app
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin
COPY . .
RUN chown -R appuser:appuser /app
USER appuser
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### CI/CD Pipeline Features
- **Linting**: black, isort, flake8, mypy
- **Security**: bandit security scanning
- **Testing**: pytest with coverage reporting
- **Docker**: Multi-platform builds
- **Deployment**: Automated deployment on merge
- **Notifications**: Slack/Discord integration (optional)

### Production Docker Compose
```yaml
version: '3.8'
services:
  app:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - REDIS_URL=${REDIS_URL}
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
    restart: unless-stopped

  postgres:
    image: postgres:15
    environment:
      - POSTGRES_DB=${POSTGRES_DB}
      - POSTGRES_USER=${POSTGRES_USER}
      - POSTGRES_PASSWORD=${POSTGRES_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    restart: unless-stopped

  celery:
    build: .
    command: celery -A shared.celery_app worker --loglevel=info
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - REDIS_URL=${REDIS_URL}
    restart: unless-stopped

volumes:
  postgres_data:
```

## Definition of Done
- [ ] Optimized Dockerfile with security best practices
- [ ] Complete docker-compose setup for all services
- [ ] CI pipeline running all quality checks
- [ ] CD pipeline deploying to staging automatically
- [ ] All GitHub Actions workflows passing
- [ ] Docker images building successfully
- [ ] Security scans passing without critical issues
- [ ] Coverage reports generated and uploaded

## Files to Create/Update
- `Dockerfile` (optimize existing)
- `docker-compose.yml` (complete existing)
- `docker-compose.prod.yml`
- `.github/workflows/ci.yml`
- `.github/workflows/deploy.yml`
- `.dockerignore`
- `scripts/deploy.sh`

## Testing
- [ ] Test Docker build process locally
- [ ] Verify all services start with docker-compose
- [ ] Test CI pipeline with sample PR
- [ ] Verify deployment pipeline works
- [ ] Test rollback mechanism
- [ ] Validate health checks work correctly

## Security Considerations
- [ ] Use non-root user in Docker containers
- [ ] Scan Docker images for vulnerabilities
- [ ] Secure secrets management in CI/CD
- [ ] Implement proper RBAC for deployments
- [ ] Use signed commits and protected branches
- [ ] Regular dependency updates

## Performance Optimization
- [ ] Multi-stage builds to reduce image size
- [ ] Layer caching optimization
- [ ] Parallel job execution in CI
- [ ] Resource limits for containers
- [ ] Health check optimization
