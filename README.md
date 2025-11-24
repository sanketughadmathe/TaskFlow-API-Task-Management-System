# 📋 TaskFlow API

A production-ready task management system built with FastAPI, showcasing senior-level development practices, clean architecture, and comprehensive feature implementation.

## 🌟 Features

- **Task Management**: Complete CRUD operations for tasks with status tracking
- **Project Organization**: Group tasks into projects with ownership management
- **User Management**: Role-based access control (Admin, Manager, User)
- **Authentication**: JWT-based authentication with refresh tokens
- **Real-time Updates**: WebSocket support for live task updates
- **File Attachments**: Upload and manage task attachments
- **Background Jobs**: Celery integration for email notifications and cleanup
- **Caching**: Redis-based caching for performance optimization
- **Rate Limiting**: Configurable rate limiting per user/endpoint
- **Full-text Search**: PostgreSQL-based search functionality
- **API Versioning**: Clean separation between API versions
- **Comprehensive Testing**: Unit, integration, and load tests
- **Production Ready**: Docker, CI/CD, monitoring, and deployment guides

## 📁 Project Structure

```
project-template/
├── app/
│   ├── main.py              # FastAPI application entry
│   └── api.py               # Versioned router registry
├── features/
│   └── products/            # Example feature
│       ├── core/            # Version-agnostic logic
│       │   ├── models.py    # SQLAlchemy models
│       │   ├── services.py  # Business logic
│       │   └── schemas.py   # Base Pydantic models
│       ├── v1/              # Version 1 API
│       │   └── routers.py   # V1 endpoints
│       └── v2/              # Version 2 API
│           ├── routers.py   # V2 endpoints
│           └── schemas.py   # V2-specific models
├── shared/
│   ├── database/            # DB connection & session
│   ├── security/            # JWT authentication
│   ├── middleware/          # Error handling & logging
│   ├── config.py            # Settings management
│   └── utils/
├── tests/
│   ├── conftest.py          # Pytest fixtures
│   └── features/
│       └── products/
│           ├── test_v1.py
│           └── test_v2.py
├── .github/
│   └── workflows/
│       └── ci.yml           # CI pipeline
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
└── .env.example
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 16+
- Docker (optional)

### Installation

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd project-template
```

2. **Install uv package manager**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

3. **Install dependencies**
```bash
uv pip install -r pyproject.toml
uv pip install ".[dev]"  # Include dev dependencies
```

4. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. **Run with Docker (Recommended)**
```bash
docker-compose up -d
```

6. **Or run locally**
```bash
# Start PostgreSQL separately
uvicorn app.main:app --reload
```

### Database Setup

The application will automatically create tables on startup. For production:

```python
# Run migration (if using Alembic)
alembic upgrade head
```

## 📚 API Documentation

Once running, access:
- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc
- **Health Check**: http://localhost:8000/health

### API Endpoints

#### Version 1 (Simple responses)
- `GET /api/v1/products` - List all products
- `GET /api/v1/products/{id}` - Get product by ID
- `POST /api/v1/products` - Create product
- `PUT /api/v1/products/{id}` - Update product
- `DELETE /api/v1/products/{id}` - Delete product

#### Version 2 (Paginated responses)
- `GET /api/v2/products?page=1&page_size=10` - Paginated products
- `GET /api/v2/products/{id}` - Get product by ID
- `POST /api/v2/products` - Create product
- `PUT /api/v2/products/{id}` - Update product
- `DELETE /api/v2/products/{id}` - Delete product

### Example: V2 Paginated Response
```json
{
  "items": [
    {
      "id": 1,
      "name": "Product 1",
      "description": "Description",
      "price": 29.99,
      "stock": 100,
      "created_at": "2024-01-01T00:00:00",
      "updated_at": "2024-01-01T00:00:00"
    }
  ],
  "metadata": {
    "page": 1,
    "page_size": 10,
    "total_items": 50,
    "total_pages": 5,
    "has_next": true,
    "has_previous": false
  }
}
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov

# Run specific test file
pytest tests/features/products/test_v1.py

# Run specific test
pytest tests/features/products/test_v1.py::test_create_product_v1
```

## 🔧 Development

### Pre-commit Hooks

```bash
# Install pre-commit hooks
pre-commit install

# Run manually
pre-commit run --all-files
```

### Code Quality

```bash
# Format code
black .

# Lint code
ruff check .

# Type check
mypy .
```

## 🏗️ Architecture Principles

### 1. Feature Isolation
Features cannot import from other features. Each feature is self-contained.

### 2. Versioning Strategy
- **Core**: Version-agnostic business logic
- **v1/v2**: Version-specific API implementations
- No cross-version imports allowed

### 3. Shared Resources
Common utilities (database, auth, config) live in `shared/` and can be imported by any feature.

### 4. Dependency Direction
```
Routers (v1/v2) → Core Services → Models
           ↓
      Shared utilities
```

## 🔐 Security

- JWT token authentication (use `shared/security/auth.py`)
- Password hashing with bcrypt
- Environment-based secret management
- SQL injection protection via SQLAlchemy ORM

## 📦 Adding a New Feature

1. Create feature directory:
```bash
mkdir -p features/users/core features/users/v1 features/users/v2
```

2. Implement core logic:
- `features/users/core/models.py` - Database models
- `features/users/core/services.py` - Business logic
- `features/users/core/schemas.py` - Base schemas

3. Implement versioned endpoints:
- `features/users/v1/routers.py` - V1 API
- `features/users/v2/routers.py` - V2 API

4. Register routers in `app/api.py`:
```python
from features.users.v1.routers import router as users_v1_router
v1_router.include_router(users_v1_router, prefix="/users")
```

## 🚢 Deployment

### Docker Production Build

```bash
docker build -t fastapi-app:latest .
docker run -p 8000:8000 --env-file .env fastapi-app:latest
```

### Environment Variables

Required in production:
- `DATABASE_URL` - PostgreSQL connection string
- `SECRET_KEY` - JWT secret (generate with `openssl rand -hex 32`)
- `ALLOWED_ORIGINS` - CORS origins

## 📝 License

MIT License - feel free to use this template for your projects!

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 📧 Support

For issues and questions, please open an issue on GitHub.
