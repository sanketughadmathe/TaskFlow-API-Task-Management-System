# Task 01: Project Setup

**Epic:** Foundation & Core Features
**Timeline:** Days 1-2
**Estimated Effort:** 16 hours

## Description
Initialize the FastAPI project using the provided boilerplate structure, configure all dependencies, set up Docker environment, and establish database connectivity.

## Acceptance Criteria

### Day 1: Project Initialization
- [ ] Initialize FastAPI project using boilerplate structure
- [ ] Configure `pyproject.toml` with all required dependencies:
  - FastAPI, Uvicorn
  - SQLAlchemy 2.0, asyncpg, Alembic
  - Pydantic V2
  - python-jose[cryptography], passlib, bcrypt
  - Redis, Celery
  - pytest, pytest-asyncio, pytest-cov, httpx
- [ ] Set up project structure following the provided architecture:
  ```
  taskflow-api/
  ├── app/
  │   ├── __init__.py
  │   ├── api.py              # Router registry
  │   └── main.py             # FastAPI instance
  ├── features/
  │   ├── auth/
  │   ├── tasks/
  │   ├── projects/
  │   └── users/
  ├── shared/
  │   ├── config.py
  │   ├── database/
  │   ├── middleware/
  │   ├── security/
  │   └── utils/
  ├── tests/
  ├── docker-compose.yml
  ├── Dockerfile
  └── pyproject.toml
  ```

### Day 2: Environment & Database Setup
- [ ] Create Docker configuration:
  - [ ] `Dockerfile` for the FastAPI application
  - [ ] `docker-compose.yml` with PostgreSQL, Redis, and app services
- [ ] Configure `shared/config.py` with environment-based settings:
  - [ ] Database configuration
  - [ ] Redis configuration
  - [ ] JWT settings
  - [ ] CORS settings
- [ ] Set up database session manager in `shared/database/session.py`:
  - [ ] Async SQLAlchemy engine
  - [ ] Session factory
  - [ ] Database dependency for FastAPI
- [ ] Initialize Alembic for database migrations:
  - [ ] Configure `alembic.ini`
  - [ ] Set up migration environment
  - [ ] Create initial migration structure

## Technical Requirements

### Dependencies (pyproject.toml)
```toml
[project]
dependencies = [
    "fastapi>=0.104.0",
    "uvicorn[standard]>=0.24.0",
    "sqlalchemy>=2.0.0",
    "asyncpg>=0.29.0",
    "alembic>=1.12.0",
    "pydantic>=2.5.0",
    "python-jose[cryptography]>=3.3.0",
    "passlib[bcrypt]>=1.7.4",
    "redis>=5.0.0",
    "celery>=5.3.0",
    "python-multipart>=0.0.6",
]

[project.optional-dependencies]
test = [
    "pytest>=7.4.0",
    "pytest-asyncio>=0.21.0",
    "pytest-cov>=4.1.0",
    "httpx>=0.25.0",
]
```

### Environment Variables
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `SECRET_KEY`: JWT secret key
- `ALGORITHM`: JWT algorithm (HS256)
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Token expiration time
- `CORS_ORIGINS`: Allowed CORS origins

### Docker Services
- **PostgreSQL**: Database service with persistent volume
- **Redis**: Cache and message broker service
- **App**: FastAPI application service

## Definition of Done
- [ ] Project structure matches the specified architecture
- [ ] All dependencies installed and configured
- [ ] Docker containers start successfully
- [ ] Database connection established
- [ ] Redis connection working
- [ ] FastAPI application starts without errors
- [ ] Basic health check endpoint responds
- [ ] Alembic migrations initialized and working

## Files to Create
- `pyproject.toml`
- `Dockerfile`
- `docker-compose.yml`
- `app/main.py`
- `app/api.py`
- `shared/config.py`
- `shared/database/session.py`
- `shared/database/__init__.py`
- `alembic.ini`
- `alembic/env.py`

## Testing
- [ ] Verify Docker containers start successfully
- [ ] Test database connectivity
- [ ] Test Redis connectivity
- [ ] Verify FastAPI application starts and serves requests
- [ ] Test basic health check endpoint

## Notes
- Use async/await patterns throughout
- Follow FastAPI best practices for project structure
- Ensure proper error handling for database connections
- Set up logging configuration early
