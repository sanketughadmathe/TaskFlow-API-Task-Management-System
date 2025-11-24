# 📋 TaskFlow API - Product Requirements Document (PRD)

## 1. Project Overview

**Project Name:** TaskFlow API
**Goal:** Build a production-ready task management system showcasing senior-level FastAPI expertise, clean architecture, and deployment skills
**Timeline:** 6 weeks
**Tech Stack:** FastAPI, PostgreSQL, SQLAlchemy 2.0 (async), Redis, Celery, Docker, pytest

## 2. Technical Foundation

### 2.1 Project Structure (Using Provided Boilerplate)
```
taskflow-api/
├── app/
│   ├── __init__.py
│   ├── api.py              # Router registry
│   └── main.py             # FastAPI instance
├── features/
│   ├── auth/
│   │   ├── core/
│   │   │   ├── models.py
│   │   │   ├── schemas.py
│   │   │   └── services.py
│   │   └── v1/
│   │       ├── routers.py
│   │       ├── schemas.py
│   │       └── dependencies.py
│   ├── tasks/
│   │   ├── core/
│   │   └── v1/
│   ├── projects/
│   │   ├── core/
│   │   └── v1/
│   └── users/
│       ├── core/
│       └── v1/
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

### 2.2 Database Schema

**Users Table:**
- `id` (UUID, primary key)
- `email` (string, unique, indexed)
- `username` (string, unique, indexed)
- `hashed_password` (string)
- `role` (enum: admin, manager, user)
- `is_active` (boolean)
- `created_at` (timestamp)
- `updated_at` (timestamp)

**Tasks Table:**
- `id` (UUID, primary key)
- `title` (string, required)
- `description` (text, nullable)
- `status` (enum: todo, in_progress, done, archived)
- `priority` (enum: low, medium, high, urgent)
- `project_id` (UUID, foreign key, nullable)
- `assignee_id` (UUID, foreign key, nullable)
- `creator_id` (UUID, foreign key, required)
- `due_date` (timestamp, nullable)
- `attachment_url` (string, nullable)
- `created_at` (timestamp)
- `updated_at` (timestamp)

**Projects Table:**
- `id` (UUID, primary key)
- `name` (string, required, unique)
- `description` (text, nullable)
- `owner_id` (UUID, foreign key, required)
- `is_active` (boolean)
- `created_at` (timestamp)
- `updated_at` (timestamp)

**Activity Logs Table:**
- `id` (UUID, primary key)
- `user_id` (UUID, foreign key)
- `action` (string: created, updated, deleted, viewed)
- `resource_type` (string: task, project, user)
- `resource_id` (UUID)
- `details` (JSONB)
- `ip_address` (string, nullable)
- `timestamp` (timestamp)

## 3. Week-by-Week Implementation Plan

### **Week 1: Foundation & Core Features (Days 1-7)**

#### Day 1-2: Project Setup
- [ ] Initialize FastAPI project using boilerplate structure
- [ ] Configure `pyproject.toml` with all dependencies:
  - FastAPI, Uvicorn
  - SQLAlchemy 2.0, asyncpg, Alembic
  - Pydantic V2
  - python-jose[cryptography], passlib, bcrypt
  - Redis, Celery
  - pytest, pytest-asyncio, pytest-cov, httpx
- [ ] Set up Docker and docker-compose.yml (postgres, redis, app)
- [ ] Configure `shared/config.py` with environment-based settings
- [ ] Set up database session manager in `shared/database/session.py`
- [ ] Initialize Alembic for migrations

#### Day 3-4: Authentication System
- [ ] Create `features/auth/core/models.py` (User model)
- [ ] Create `features/auth/core/schemas.py`:
  - UserCreate, UserLogin, UserResponse
  - Token, TokenData, RefreshToken
- [ ] Implement `features/auth/core/services.py`:
  - `create_user()` - registration logic
  - `authenticate_user()` - login validation
  - `create_access_token()` - JWT generation
  - `create_refresh_token()` - refresh token generation
  - `verify_token()` - token validation
- [ ] Set up `shared/security/auth.py`:
  - Password hashing utilities
  - JWT encoding/decoding
  - OAuth2PasswordBearer dependency
- [ ] Create `features/auth/v1/routers.py`:
  - `POST /api/v1/auth/register`
  - `POST /api/v1/auth/login`
  - `POST /api/v1/auth/refresh`
- [ ] Create `features/auth/v1/dependencies.py`:
  - `get_current_user()` dependency
  - `get_current_active_user()` dependency
  - Role-based dependencies: `require_admin()`, `require_manager()`

#### Day 5-7: Tasks Feature (Core CRUD)
- [ ] Create `features/tasks/core/models.py` (Task model with relationships)
- [ ] Create `features/tasks/core/schemas.py`:
  - TaskCreate, TaskUpdate, TaskResponse
  - TaskFilter (for query parameters)
  - PaginatedTaskResponse
- [ ] Implement `features/tasks/core/services.py`:
  - `create_task()` - with ownership validation
  - `get_tasks()` - with filters (status, priority, assignee, project)
  - `get_task_by_id()` - with ownership check
  - `update_task()` - with permission validation
  - `delete_task()` - soft delete with permission check
  - `assign_task()` - assignment logic
- [ ] Create `features/tasks/v1/routers.py`:
  - `GET /api/v1/tasks` (pagination, filtering)
  - `POST /api/v1/tasks`
  - `GET /api/v1/tasks/{id}`
  - `PATCH /api/v1/tasks/{id}`
  - `DELETE /api/v1/tasks/{id}`
- [ ] Implement RBAC logic:
  - Users can only modify their own tasks
  - Managers can modify tasks in their projects
  - Admins can modify all tasks

### **Week 2: Projects & Advanced Auth (Days 8-14)**

#### Day 8-9: Projects Feature
- [ ] Create `features/projects/core/models.py` (Project model)
- [ ] Create `features/projects/core/schemas.py`:
  - ProjectCreate, ProjectUpdate, ProjectResponse
  - ProjectWithTasks (includes task list)
- [ ] Implement `features/projects/core/services.py`:
  - `create_project()`
  - `get_projects()` - filtered by user access
  - `get_project_by_id()` - with tasks
  - `update_project()`
  - `delete_project()` - cascade considerations
- [ ] Create `features/projects/v1/routers.py`:
  - `GET /api/v1/projects`
  - `POST /api/v1/projects`
  - `GET /api/v1/projects/{id}`
  - `PATCH /api/v1/projects/{id}`
  - `DELETE /api/v1/projects/{id}`

#### Day 10-11: Users Management
- [ ] Create `features/users/core/services.py`:
  - `get_users()` - admin only
  - `get_user_by_id()`
  - `update_user()` - self or admin
  - `deactivate_user()` - admin only
- [ ] Create `features/users/v1/routers.py`:
  - `GET /api/v1/users` (admin only)
  - `GET /api/v1/users/{id}`
  - `GET /api/v1/users/me` (current user profile)
  - `PATCH /api/v1/users/{id}`
  - `DELETE /api/v1/users/{id}` (deactivate)

#### Day 12-14: Middleware & Error Handling
- [ ] Implement `shared/middleware/error_handler.py`:
  - Global exception handler for common errors
  - Custom exception classes (NotFoundError, UnauthorizedError, etc.)
- [ ] Implement `shared/middleware/logging_middleware.py`:
  - Request/response logging
  - Execution time tracking
- [ ] Create `shared/utils/logging_config.py`:
  - Structured logging configuration
  - Log rotation setup
- [ ] Set up Activity Logs:
  - Create activity log model
  - Implement logging service
  - Add audit trail for CRUD operations

### **Week 3: Redis, Caching & Background Tasks (Days 15-21)**

#### Day 15-16: Redis Integration
- [ ] Set up Redis connection in `shared/database/redis.py`
- [ ] Implement caching utilities in `shared/utils/cache.py`:
  - Cache decorator for functions
  - Cache invalidation helpers
- [ ] Add caching to frequently accessed endpoints:
  - Cache user sessions (30 min TTL)
  - Cache project lists (5 min TTL)
  - Cache task counts/statistics (2 min TTL)
- [ ] Implement cache warming strategy for common queries

#### Day 17-18: Rate Limiting
- [ ] Create `shared/middleware/rate_limiter.py`:
  - Redis-based rate limiting
  - Per-user rate limits (configurable)
  - Different limits for authenticated/anonymous users
- [ ] Apply rate limiting to endpoints:
  - Auth endpoints: 5 requests/minute
  - Read endpoints: 100 requests/minute
  - Write endpoints: 30 requests/minute
- [ ] Add rate limit headers to responses
- [ ] Create admin endpoint to view/reset rate limits

#### Day 19-21: Background Tasks & Celery
- [ ] Set up Celery configuration in `shared/celery_app.py`
- [ ] Create background task modules:
  - `shared/tasks/email_tasks.py` - email notifications
  - `shared/tasks/cleanup_tasks.py` - data cleanup jobs
- [ ] Implement email notification system:
  - Task assignment notifications
  - Task due date reminders
  - Project updates
- [ ] Add FastAPI BackgroundTasks for lightweight operations:
  - Activity log creation
  - Cache invalidation
- [ ] Create Celery beat schedule for periodic tasks:
  - Daily cleanup of old logs
  - Weekly project status reports

### **Week 4: Advanced Features (Days 22-28)**

#### Day 22-23: Database Migrations & Search
- [ ] Create comprehensive Alembic migrations for all models
- [ ] Add migration scripts for:
  - Initial schema
  - Add indexes for performance
  - Add full-text search indexes
- [ ] Implement full-text search using PostgreSQL:
  - Create `ts_vector` column on tasks table
  - Add GIN index for search
  - Create search service in `features/tasks/core/services.py`
- [ ] Add search endpoint:
  - `GET /api/v1/tasks/search?q=<query>`

#### Day 24-25: File Upload for Attachments
- [ ] Create `shared/utils/file_storage.py`:
  - Local file storage implementation
  - File validation (type, size)
  - Secure filename generation
- [ ] Add attachment endpoints:
  - `POST /api/v1/tasks/{id}/attachments`
  - `GET /api/v1/tasks/{id}/attachments/{file_id}`
  - `DELETE /api/v1/tasks/{id}/attachments/{file_id}`
- [ ] Implement file size limits and allowed extensions
- [ ] Add cleanup for orphaned files

#### Day 26-28: WebSocket for Real-Time Updates
- [ ] Set up WebSocket endpoint in `app/main.py`
- [ ] Create `shared/websocket/manager.py`:
  - Connection manager for WebSocket clients
  - Room-based broadcasting (by project)
- [ ] Implement WebSocket endpoint:
  - `WS /api/v1/ws/tasks` - real-time task updates
- [ ] Broadcast events:
  - Task created/updated/deleted
  - Task assigned
  - Comment added (if implemented)
- [ ] Add authentication for WebSocket connections
- [ ] Create simple WebSocket test client (HTML page)

### **Week 5: Testing & Quality (Days 29-35)**

#### Day 29-30: Unit Tests
- [ ] Set up pytest configuration in `tests/conftest.py`:
  - Database fixtures (test database)
  - User fixtures (different roles)
  - Authentication fixtures (tokens)
- [ ] Write unit tests for services:
  - `tests/unit/test_auth_service.py` - 15+ tests
  - `tests/unit/test_task_service.py` - 20+ tests
  - `tests/unit/test_project_service.py` - 15+ tests
  - `tests/unit/test_user_service.py` - 10+ tests
- [ ] Test edge cases and error conditions
- [ ] Achieve >80% coverage for service layer

#### Day 31-32: Integration Tests
- [ ] Write integration tests for API endpoints:
  - `tests/integration/test_auth_endpoints.py`
  - `tests/integration/test_task_endpoints.py`
  - `tests/integration/test_project_endpoints.py`
  - `tests/integration/test_user_endpoints.py`
- [ ] Test full request/response cycles
- [ ] Test authentication and authorization flows
- [ ] Test pagination and filtering
- [ ] Test error responses and status codes
- [ ] Achieve >75% overall test coverage

#### Day 33-34: Load Testing & Security
- [ ] Create `tests/load/locustfile.py`:
  - Simulate 100+ concurrent users
  - Test read-heavy workload
  - Test write operations under load
  - Measure response times and throughput
- [ ] Run load tests and document results
- [ ] Perform basic security checks:
  - SQL injection prevention (verify ORM usage)
  - XSS prevention in responses
  - CORS configuration
  - Rate limiting effectiveness
  - JWT token security

#### Day 35: API Documentation
- [ ] Enhance OpenAPI documentation:
  - Add detailed descriptions for all endpoints
  - Include request/response examples
  - Document error codes
  - Add authentication examples
- [ ] Create `docs/API.md`:
  - Comprehensive endpoint documentation
  - cURL examples for each endpoint
  - Postman collection export
- [ ] Add API versioning documentation

### **Week 6: Deployment & Documentation (Days 36-42)**

#### Day 36-37: Docker & CI/CD
- [ ] Optimize Dockerfile (multi-stage build):
  - Build stage for dependencies
  - Runtime stage with minimal image
  - Security scanning in build
- [ ] Complete `docker-compose.yml`:
  - App service
  - PostgreSQL service
  - Redis service
  - Celery worker service
  - Celery beat service (for scheduled tasks)
- [ ] Create `.github/workflows/ci.yml`:
  - Linting (black, isort, flake8)
  - Type checking (mypy)
  - Security scan (bandit)
  - Run all tests
  - Coverage report
- [ ] Create `.github/workflows/deploy.yml`:
  - Build Docker image
  - Push to registry
  - Deploy to staging on main branch

#### Day 38-39: Deployment to Render/Railway
- [ ] Set up Render/Railway account
- [ ] Configure environment variables:
  - Database URL
  - Redis URL
  - JWT secrets
  - CORS origins
- [ ] Deploy PostgreSQL database
- [ ] Deploy Redis instance
- [ ] Deploy API application
- [ ] Deploy Celery worker
- [ ] Set up health check endpoints:
  - `GET /health` - basic health check
  - `GET /ready` - readiness check (DB + Redis)
- [ ] Configure custom domain (if available)
- [ ] Test deployed application thoroughly

#### Day 40-42: Documentation & Polish
- [ ] Create comprehensive `README.md`:
  - Project overview with emojis
  - Key features list
  - Architecture diagram (create with Excalidraw)
  - Quick start guide
  - API documentation link
  - Testing instructions
  - Deployment guide
  - Performance benchmarks from load tests
  - Live demo link
  - Screenshots/GIFs of API responses
- [ ] Create `docs/ARCHITECTURE.md`:
  - System design diagram
  - Database schema diagram
  - Request flow diagrams
  - Technology choices explanation
- [ ] Create `docs/DEPLOYMENT.md`:
  - Step-by-step deployment instructions
  - Environment variables documentation
  - Scaling considerations
- [ ] Create `docs/DEVELOPMENT.md`:
  - Local setup instructions
  - Running with Docker
  - Running tests
  - Code style guide
- [ ] Create `docs/TESTING.md`:
  - Testing strategy
  - How to run unit tests
  - How to run integration tests
  - How to run load tests
  - Coverage reports
- [ ] Create `CHANGELOG.md` with version history
- [ ] Create `CONTRIBUTING.md` (optional)
- [ ] Polish commit history (ensure conventional commits)
- [ ] Final testing of all features
- [ ] Performance optimization pass

## 4. API Endpoints Specification

### Authentication (`/api/v1/auth`)
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/register` | Register new user | No |
| POST | `/login` | Login and get tokens | No |
| POST | `/refresh` | Refresh access token | Yes (Refresh Token) |

### Tasks (`/api/v1/tasks`)
| Method | Endpoint | Description | Auth Required | Roles |
|--------|----------|-------------|---------------|-------|
| GET | `/` | List tasks (filtered, paginated) | Yes | All |
| POST | `/` | Create new task | Yes | All |
| GET | `/{id}` | Get task by ID | Yes | All |
| PATCH | `/{id}` | Update task | Yes | Owner/Manager/Admin |
| DELETE | `/{id}` | Delete task | Yes | Owner/Manager/Admin |
| GET | `/search` | Full-text search tasks | Yes | All |
| POST | `/{id}/attachments` | Upload attachment | Yes | Owner/Manager/Admin |

### Projects (`/api/v1/projects`)
| Method | Endpoint | Description | Auth Required | Roles |
|--------|----------|-------------|---------------|-------|
| GET | `/` | List projects | Yes | All |
| POST | `/` | Create project | Yes | Manager/Admin |
| GET | `/{id}` | Get project with tasks | Yes | All |
| PATCH | `/{id}` | Update project | Yes | Owner/Admin |
| DELETE | `/{id}` | Delete project | Yes | Owner/Admin |

### Users (`/api/v1/users`)
| Method | Endpoint | Description | Auth Required | Roles |
|--------|----------|-------------|---------------|-------|
| GET | `/` | List all users | Yes | Admin |
| GET | `/me` | Get current user profile | Yes | All |
| GET | `/{id}` | Get user by ID | Yes | All |
| PATCH | `/{id}` | Update user | Yes | Self/Admin |
| DELETE | `/{id}` | Deactivate user | Yes | Admin |

### Health (`/`)
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/health` | Basic health check | No |
| GET | `/ready` | Readiness check (DB + Redis) | No |
| GET | `/metrics` | Prometheus metrics (optional) | No |

### WebSocket (`/api/v1/ws`)
| Endpoint | Description | Auth Required |
|----------|-------------|---------------|
| `/tasks` | Real-time task updates | Yes |

## 5. Non-Functional Requirements

### Performance
- API response time: <200ms for 95th percentile
- Support 100+ concurrent users
- Database query optimization with proper indexes
- Caching for frequently accessed data

### Security
- JWT-based authentication with refresh tokens
- Password hashing with bcrypt
- Role-based access control (RBAC)
- Rate limiting per user
- Input validation with Pydantic
- SQL injection prevention via ORM
- CORS configuration for allowed origins

### Scalability
- Async/await for I/O operations
- Connection pooling for database
- Redis for distributed caching
- Celery for background job processing
- Horizontal scaling ready (stateless API)

### Observability
- Structured logging (JSON format)
- Request/response logging middleware
- Activity audit trail
- Health check endpoints
- Error tracking with proper status codes

## 6. Quality Metrics

### Code Quality
- Test coverage: ≥75%
- Type hints on all functions
- Linting: black, isort, flake8
- Code documentation with docstrings
- Conventional commit messages

### Documentation Quality
- Comprehensive README with diagrams
- API documentation with examples
- Architecture documentation
- Deployment guide
- Testing guide

## 7. Deliverables Checklist

### Code
- [ ] Complete FastAPI application with all features
- [ ] Unit tests (≥75% coverage)
- [ ] Integration tests
- [ ] Load tests
- [ ] Docker configuration
- [ ] CI/CD pipeline

### Documentation
- [ ] README.md with architecture diagram
- [ ] docs/ARCHITECTURE.md
- [ ] docs/API.md
- [ ] docs/DEPLOYMENT.md
- [ ] docs/DEVELOPMENT.md
- [ ] docs/TESTING.md
- [ ] CHANGELOG.md

### Deployment
- [ ] Deployed to Render/Railway
- [ ] Live demo link
- [ ] Health checks working
- [ ] Environment configuration documented

### GitHub
- [ ] Clean commit history (conventional commits)
- [ ] GitHub Actions workflows running
- [ ] Professional README with badges
- [ ] Performance benchmark results documented

## 8. Success Criteria

✅ All endpoints implemented and working
✅ Authentication and authorization functional
✅ Database migrations set up
✅ Redis caching implemented
✅ Background tasks with Celery working
✅ File upload functional
✅ WebSocket real-time updates working
✅ Test coverage ≥75%
✅ Load tests passing (100+ concurrent users)
✅ Successfully deployed to production
✅ Comprehensive documentation
✅ Professional README with live demo
