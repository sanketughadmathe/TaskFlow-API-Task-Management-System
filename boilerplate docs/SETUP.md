# Complete Setup Guide

This guide will walk you through setting up the FastAPI Versioned Boilerplate from scratch.

## 📋 Prerequisites

Before starting, ensure you have:
- Python 3.11 or higher
- Git
- Docker & Docker Compose (optional but recommended)
- PostgreSQL 16+ (if not using Docker)

## 🚀 Step-by-Step Setup

### Step 1: Create Project Structure

```bash
# Create main project directory
mkdir fastapi-versioned-project
cd fastapi-versioned-project

# Create all directories
mkdir -p app
mkdir -p features/products/core features/products/v1 features/products/v2
mkdir -p shared/database shared/security shared/middleware shared/utils
mkdir -p tests/features/products
mkdir -p docs
mkdir -p .github/workflows
```

### Step 2: Create __init__.py Files

```bash
# Create all __init__.py files
touch app/__init__.py
touch features/__init__.py
touch features/products/__init__.py
touch features/products/core/__init__.py
touch features/products/v1/__init__.py
touch features/products/v2/__init__.py
touch shared/__init__.py
touch shared/database/__init__.py
touch shared/security/__init__.py
touch shared/middleware/__init__.py
touch shared/utils/__init__.py
touch tests/__init__.py
touch tests/features/__init__.py
touch tests/features/products/__init__.py
```

### Step 3: Copy All Boilerplate Files

Copy the provided boilerplate code into these files:

**Core Application:**
- `app/main.py` - FastAPI application entry point
- `app/api.py` - Versioned router registry

**Shared Components:**
- `shared/config.py` - Application settings
- `shared/database/session.py` - Database session manager
- `shared/security/auth.py` - JWT authentication
- `shared/middleware/error_handler.py` - Error handling
- `shared/middleware/logging_middleware.py` - Request logging
- `shared/utils/logging_config.py` - Logging configuration

**Product Feature:**
- `features/products/core/models.py` - Product database models
- `features/products/core/schemas.py` - Base product schemas
- `features/products/core/services.py` - Product business logic
- `features/products/v1/routers.py` - V1 product API
- `features/products/v2/routers.py` - V2 product API
- `features/products/v2/schemas.py` - V2 specific schemas

**Tests:**
- `tests/conftest.py` - Pytest configuration
- `tests/features/products/test_v1.py` - V1 tests
- `tests/features/products/test_v2.py` - V2 tests

**Configuration Files:**
- `pyproject.toml` - Package configuration
- `Dockerfile` - Docker build instructions
- `docker-compose.yml` - Docker services
- `.gitignore` - Git ignore rules
- `.env.example` - Environment variables template
- `.pre-commit-config.yaml` - Pre-commit hooks
- `.github/workflows/ci.yml` - CI pipeline
- `Makefile` - Common commands
- `README.md` - Project documentation
- `docs/architecture.md` - Architecture documentation

### Step 4: Install UV Package Manager

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh

# Add to PATH (add to ~/.bashrc or ~/.zshrc)
export PATH="$HOME/.cargo/bin:$PATH"

# Reload shell
source ~/.bashrc  # or source ~/.zshrc
```

### Step 5: Set Up Environment Variables

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your configuration
# Generate a secret key:
openssl rand -hex 32

# Update DATABASE_URL if needed
```

Your `.env` should look like:
```env
PROJECT_NAME=FastAPI Versioned Boilerplate
VERSION=1.0.0
API_PREFIX=/api
DEBUG=true

DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/appdb
DB_ECHO_LOG=false

SECRET_KEY=your-generated-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

ALLOWED_ORIGINS=["http://localhost:3000","http://localhost:8000"]

LOG_LEVEL=INFO
```

### Step 6: Install Dependencies

#### Option A: Using UV (Recommended)
```bash
# Install dependencies
uv pip install --system -r pyproject.toml

# Install dev dependencies
uv pip install --system ".[dev]"
```

#### Option B: Using pip
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"
```

### Step 7: Set Up Pre-commit Hooks

```bash
pre-commit install

# Test pre-commit hooks
pre-commit run --all-files
```

### Step 8: Start the Application

#### Option A: Using Docker (Recommended)
```bash
# Start all services (app + PostgreSQL + pgAdmin)
docker-compose up -d

# View logs
docker-compose logs -f app

# Stop services
docker-compose down
```

Access:
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/api/docs
- **pgAdmin**: http://localhost:5050 (admin@admin.com / admin)

#### Option B: Local Development

1. **Start PostgreSQL:**
```bash
# Using Docker
docker run -d \
  --name postgres \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=appdb \
  -p 5432:5432 \
  postgres:16-alpine

# Or install PostgreSQL locally
```

2. **Run application:**
```bash
# Using make
make dev

# Or directly
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Step 9: Initialize Database

The application will automatically create tables on first run. Verify:

```bash
# Access PostgreSQL
docker exec -it postgres_db psql -U postgres -d appdb

# List tables
\dt

# You should see: products table
```

### Step 10: Test the Application

#### Run Tests
```bash
# Run all tests
make test

# Or
pytest

# Run with coverage
pytest --cov --cov-report=html
open htmlcov/index.html
```

#### Test API Manually

**Create a product (V1):**
```bash
curl -X POST "http://localhost:8000/api/v1/products" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Product",
    "description": "A test product",
    "price": 29.99,
    "stock": 100
  }'
```

**Get products (V1 - Simple list):**
```bash
curl "http://localhost:8000/api/v1/products"
```

**Get products (V2 - Paginated):**
```bash
curl "http://localhost:8000/api/v2/products?page=1&page_size=10"
```

### Step 11: Verify Everything Works

Check these endpoints:
- ✅ http://localhost:8000/health
- ✅ http://localhost:8000/api/docs
- ✅ http://localhost:8000/api/v1/products
- ✅ http://localhost:8000/api/v2/products

## 🔧 Development Workflow

### Making Changes

1. **Create a new branch:**
```bash
git checkout -b feature/my-feature
```

2. **Make your changes**

3. **Run tests:**
```bash
make test
```

4. **Run linters:**
```bash
make lint
```

5. **Format code:**
```bash
make format
```

6. **Commit (pre-commit hooks will run):**
```bash
git add .
git commit -m "Add new feature"
```

### Adding a New Feature

Example: Adding a "Users" feature

1. **Create structure:**
```bash
mkdir -p features/users/core features/users/v1 features/users/v2
touch features/users/__init__.py
touch features/users/core/__init__.py
touch features/users/v1/__init__.py
touch features/users/v2/__init__.py
```

2. **Create models** (`features/users/core/models.py`):
```python
from shared.database.session import Base
from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(100), unique=True)
    email: Mapped[str] = mapped_column(String(255), unique=True)
```

3. **Create service** (`features/users/core/services.py`)

4. **Create v1 router** (`features/users/v1/routers.py`)

5. **Register in API** (`app/api.py`):
```python
from features.users.v1.routers import router as users_v1_router
v1_router.include_router(users_v1_router, prefix="/users")
```

## 🐛 Troubleshooting

### Database Connection Issues

```bash
# Check if PostgreSQL is running
docker ps | grep postgres

# Check logs
docker logs postgres_db

# Restart PostgreSQL
docker restart postgres_db
```

### Import Errors

```bash
# Ensure you're in project root
pwd

# Check PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:${PWD}"

# Reinstall in development mode
uv pip install --system -e .
```

### Port Already in Use

```bash
# Find process using port 8000
lsof -i :8000

# Kill process
kill -9 <PID>

# Or change port in docker-compose.yml
ports:
  - "8001:8000"
```

### Docker Issues

```bash
# Remove all containers and start fresh
docker-compose down -v
docker-compose up -d --build

# Clean Docker cache
docker system prune -a
```

## 📚 Next Steps

1. **Read the architecture docs**: `docs/architecture.md`
2. **Customize the project** for your needs
3. **Add authentication** to protected endpoints
4. **Set up CI/CD** (GitHub Actions is already configured)
5. **Deploy to production** (see README.md deployment section)

## 🎉 You're All Set!

Your FastAPI versioned project is now ready for development. Happy coding!

For questions or issues:
- Check the README.md
- Read architecture documentation
- Open an issue on GitHub
