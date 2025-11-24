# Task 13: Unit Tests

**Epic:** Testing & Quality
**Timeline:** Days 29-30
**Estimated Effort:** 16 hours

## Description
Create comprehensive unit tests for all service layers, achieving >80% coverage for business logic, with proper fixtures, mocking, and edge case testing.

## Acceptance Criteria

### Day 29: Test Infrastructure & Auth/User Tests
- [ ] Set up pytest configuration in `tests/conftest.py`:
  - [ ] Database fixtures (test database with cleanup)
  - [ ] User fixtures (different roles: admin, manager, user)
  - [ ] Authentication fixtures (valid/invalid tokens)
  - [ ] Mock fixtures for external services
  - [ ] Async test support configuration
- [ ] Write unit tests for authentication service (`tests/unit/test_auth_service.py`):
  - [ ] User registration (valid/invalid data)
  - [ ] User authentication (correct/incorrect credentials)
  - [ ] JWT token generation and validation
  - [ ] Password hashing and verification
  - [ ] Refresh token functionality
  - [ ] Edge cases and error conditions (15+ tests)
- [ ] Write unit tests for user service (`tests/unit/test_user_service.py`):
  - [ ] User CRUD operations
  - [ ] User profile management
  - [ ] Password change functionality
  - [ ] User role management
  - [ ] User deactivation/reactivation (10+ tests)

### Day 30: Task/Project Service Tests & Coverage
- [ ] Write unit tests for task service (`tests/unit/test_task_service.py`):
  - [ ] Task CRUD operations with permissions
  - [ ] Task assignment and unassignment
  - [ ] Task filtering and pagination
  - [ ] Task search functionality
  - [ ] Task status transitions
  - [ ] Edge cases and validation (20+ tests)
- [ ] Write unit tests for project service (`tests/unit/test_project_service.py`):
  - [ ] Project CRUD operations
  - [ ] Project membership management
  - [ ] Project access control
  - [ ] Project-task relationships
  - [ ] Project statistics and analytics (15+ tests)
- [ ] Achieve >80% coverage for service layer:
  - [ ] Run coverage analysis
  - [ ] Identify and test uncovered code paths
  - [ ] Add tests for edge cases and error conditions

## Technical Requirements

### Test Configuration
```python
# tests/conftest.py
import pytest
import asyncio
from typing import AsyncGenerator, Generator
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.main import app
from shared.database.base import Base
from shared.database.session import get_db
from shared.config import settings
from features.auth.core.models import User
from features.tasks.core.models import Task
from features.projects.core.models import Project

# Test database URL
TEST_DATABASE_URL = "postgresql+asyncpg://test:test@localhost/taskflow_test"

# Create test engine
test_engine = create_async_engine(TEST_DATABASE_URL, echo=False)
TestSessionLocal = sessionmaker(
    test_engine, class_=AsyncSession, expire_on_commit=False
)

@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="session")
async def setup_database():
    """Create test database tables"""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest.fixture
async def db_session(setup_database) -> AsyncGenerator[AsyncSession, None]:
    """Create a database session for testing"""
    async with TestSessionLocal() as session:
        yield session
        await session.rollback()

@pytest.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Create test client with database session override"""

    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()

@pytest.fixture
async def admin_user(db_session: AsyncSession) -> User:
    """Create admin user for testing"""
    from features.auth.core.services import AuthService

    auth_service = AuthService(db_session)
    user_data = {
        "email": "admin@test.com",
        "username": "admin",
        "password": "testpassword123",
        "role": "admin"
    }
    return await auth_service.create_user(user_data)

@pytest.fixture
async def manager_user(db_session: AsyncSession) -> User:
    """Create manager user for testing"""
    from features.auth.core.services import AuthService

    auth_service = AuthService(db_session)
    user_data = {
        "email": "manager@test.com",
        "username": "manager",
        "password": "testpassword123",
        "role": "manager"
    }
    return await auth_service.create_user(user_data)

@pytest.fixture
async def regular_user(db_session: AsyncSession) -> User:
    """Create regular user for testing"""
    from features.auth.core.services import AuthService

    auth_service = AuthService(db_session)
    user_data = {
        "email": "user@test.com",
        "username": "user",
        "password": "testpassword123",
        "role": "user"
    }
    return await auth_service.create_user(user_data)

@pytest.fixture
def valid_jwt_token(admin_user: User) -> str:
    """Generate valid JWT token for testing"""
    from shared.security.auth import create_access_token
    return create_access_token(data={"sub": str(admin_user.id)})

@pytest.fixture
def invalid_jwt_token() -> str:
    """Generate invalid JWT token for testing"""
    return "invalid.jwt.token"
```

### Authentication Service Tests
```python
# tests/unit/test_auth_service.py
import pytest
from unittest.mock import Mock, patch
from features.auth.core.services import AuthService
from features.auth.core.schemas import UserCreate, UserLogin
from shared.exceptions import UnauthorizedError, ConflictError

class TestAuthService:

    @pytest.fixture
    def auth_service(self, db_session):
        return AuthService(db_session)

    @pytest.mark.asyncio
    async def test_create_user_success(self, auth_service, db_session):
        """Test successful user creation"""
        user_data = UserCreate(
            email="test@example.com",
            username="testuser",
            password="securepassword123",
            role="user"
        )

        user = await auth_service.create_user(user_data)

        assert user.email == "test@example.com"
        assert user.username == "testuser"
        assert user.role == "user"
        assert user.is_active is True
        assert user.hashed_password != "securepassword123"  # Should be hashed

    @pytest.mark.asyncio
    async def test_create_user_duplicate_email(self, auth_service, regular_user):
        """Test user creation with duplicate email"""
        user_data = UserCreate(
            email=regular_user.email,
            username="different_username",
            password="securepassword123",
            role="user"
        )

        with pytest.raises(ConflictError) as exc_info:
            await auth_service.create_user(user_data)

        assert "email already exists" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_create_user_duplicate_username(self, auth_service, regular_user):
        """Test user creation with duplicate username"""
        user_data = UserCreate(
            email="different@example.com",
            username=regular_user.username,
            password="securepassword123",
            role="user"
        )

        with pytest.raises(ConflictError) as exc_info:
            await auth_service.create_user(user_data)

        assert "username already exists" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_authenticate_user_success(self, auth_service, regular_user):
        """Test successful user authentication"""
        login_data = UserLogin(
            username=regular_user.username,
            password="testpassword123"
        )

        authenticated_user = await auth_service.authenticate_user(login_data)

        assert authenticated_user.id == regular_user.id
        assert authenticated_user.email == regular_user.email

    @pytest.mark.asyncio
    async def test_authenticate_user_wrong_password(self, auth_service, regular_user):
        """Test authentication with wrong password"""
        login_data = UserLogin(
            username=regular_user.username,
            password="wrongpassword"
        )

        with pytest.raises(UnauthorizedError):
            await auth_service.authenticate_user(login_data)

    @pytest.mark.asyncio
    async def test_authenticate_user_nonexistent(self, auth_service):
        """Test authentication with non-existent user"""
        login_data = UserLogin(
            username="nonexistent",
            password="password"
        )

        with pytest.raises(UnauthorizedError):
            await auth_service.authenticate_user(login_data)

    @pytest.mark.asyncio
    async def test_authenticate_inactive_user(self, auth_service, db_session):
        """Test authentication with inactive user"""
        # Create inactive user
        user_data = UserCreate(
            email="inactive@example.com",
            username="inactive",
            password="password123",
            role="user"
        )
        user = await auth_service.create_user(user_data)
        user.is_active = False
        await db_session.commit()

        login_data = UserLogin(
            username="inactive",
            password="password123"
        )

        with pytest.raises(UnauthorizedError) as exc_info:
            await auth_service.authenticate_user(login_data)

        assert "inactive" in str(exc_info.value).lower()

    def test_create_access_token(self, auth_service):
        """Test JWT access token creation"""
        user_id = "123e4567-e89b-12d3-a456-426614174000"
        token = auth_service.create_access_token(data={"sub": user_id})

        assert isinstance(token, str)
        assert len(token) > 0
        assert "." in token  # JWT format

    def test_verify_token_valid(self, auth_service, valid_jwt_token):
        """Test valid token verification"""
        payload = auth_service.verify_token(valid_jwt_token)

        assert "sub" in payload
        assert "exp" in payload

    def test_verify_token_invalid(self, auth_service, invalid_jwt_token):
        """Test invalid token verification"""
        with pytest.raises(UnauthorizedError):
            auth_service.verify_token(invalid_jwt_token)

    def test_verify_token_expired(self, auth_service):
        """Test expired token verification"""
        # Create token with past expiration
        with patch('shared.security.auth.datetime') as mock_datetime:
            mock_datetime.utcnow.return_value = datetime(2020, 1, 1)
            expired_token = auth_service.create_access_token(
                data={"sub": "test"}, expires_delta=timedelta(minutes=-1)
            )

        with pytest.raises(UnauthorizedError):
            auth_service.verify_token(expired_token)

    @pytest.mark.asyncio
    async def test_password_hashing(self, auth_service):
        """Test password hashing functionality"""
        password = "testpassword123"
        hashed = auth_service.hash_password(password)

        assert hashed != password
        assert auth_service.verify_password(password, hashed) is True
        assert auth_service.verify_password("wrongpassword", hashed) is False

    @pytest.mark.asyncio
    async def test_create_refresh_token(self, auth_service, regular_user):
        """Test refresh token creation"""
        refresh_token = await auth_service.create_refresh_token(regular_user.id)

        assert isinstance(refresh_token, str)
        assert len(refresh_token) > 0

    @pytest.mark.asyncio
    async def test_refresh_access_token(self, auth_service, regular_user):
        """Test access token refresh"""
        refresh_token = await auth_service.create_refresh_token(regular_user.id)
        new_access_token = await auth_service.refresh_access_token(refresh_token)

        assert isinstance(new_access_token, str)
        assert len(new_access_token) > 0

        # Verify new token is valid
        payload = auth_service.verify_token(new_access_token)
        assert payload["sub"] == str(regular_user.id)
```

### Task Service Tests
```python
# tests/unit/test_task_service.py
import pytest
from uuid import uuid4
from features.tasks.core.services import TaskService
from features.tasks.core.schemas import TaskCreate, TaskUpdate, TaskFilter
from shared.exceptions import NotFoundError, ForbiddenError

class TestTaskService:

    @pytest.fixture
    def task_service(self, db_session):
        return TaskService(db_session)

    @pytest.mark.asyncio
    async def test_create_task_success(self, task_service, regular_user):
        """Test successful task creation"""
        task_data = TaskCreate(
            title="Test Task",
            description="Test Description",
            status="todo",
            priority="medium"
        )

        task = await task_service.create_task(task_data, regular_user)

        assert task.title == "Test Task"
        assert task.description == "Test Description"
        assert task.status == "todo"
        assert task.priority == "medium"
        assert task.creator_id == regular_user.id

    @pytest.mark.asyncio
    async def test_create_task_with_assignment(
        self,
        task_service,
        regular_user,
        manager_user
    ):
        """Test task creation with assignment"""
        task_data = TaskCreate(
            title="Assigned Task",
            description="Task with assignee",
            status="todo",
            priority="high",
            assignee_id=manager_user.id
        )

        task = await task_service.create_task(task_data, regular_user)

        assert task.assignee_id == manager_user.id
        assert task.creator_id == regular_user.id

    @pytest.mark.asyncio
    async def test_get_task_by_id_success(self, task_service, regular_user):
        """Test successful task retrieval"""
        # Create task first
        task_data = TaskCreate(title="Test Task", status="todo", priority="low")
        created_task = await task_service.create_task(task_data, regular_user)

        # Retrieve task
        retrieved_task = await task_service.get_task_by_id(
            created_task.id, regular_user
        )

        assert retrieved_task.id == created_task.id
        assert retrieved_task.title == "Test Task"

    @pytest.mark.asyncio
    async def test_get_task_by_id_not_found(self, task_service, regular_user):
        """Test task retrieval with non-existent ID"""
        non_existent_id = uuid4()

        with pytest.raises(NotFoundError):
            await task_service.get_task_by_id(non_existent_id, regular_user)

    @pytest.mark.asyncio
    async def test_get_task_by_id_permission_denied(
        self,
        task_service,
        regular_user,
        manager_user
    ):
        """Test task retrieval with insufficient permissions"""
        # Create task as regular user
        task_data = TaskCreate(title="Private Task", status="todo", priority="low")
        created_task = await task_service.create_task(task_data, regular_user)

        # Try to access as different user (should fail for non-admin)
        with pytest.raises(ForbiddenError):
            await task_service.get_task_by_id(created_task.id, manager_user)

    @pytest.mark.asyncio
    async def test_update_task_success(self, task_service, regular_user):
        """Test successful task update"""
        # Create task
        task_data = TaskCreate(title="Original Title", status="todo", priority="low")
        task = await task_service.create_task(task_data, regular_user)

        # Update task
        update_data = TaskUpdate(
            title="Updated Title",
            status="in_progress",
            priority="high"
        )
        updated_task = await task_service.update_task(
            task.id, update_data, regular_user
        )

        assert updated_task.title == "Updated Title"
        assert updated_task.status == "in_progress"
        assert updated_task.priority == "high"

    @pytest.mark.asyncio
    async def test_update_task_permission_denied(
        self,
        task_service,
        regular_user,
        manager_user
    ):
        """Test task update with insufficient permissions"""
        # Create task as regular user
        task_data = TaskCreate(title="Test Task", status="todo", priority="low")
        task = await task_service.create_task(task_data, regular_user)

        # Try to update as different user
        update_data = TaskUpdate(title="Hacked Title")

        with pytest.raises(ForbiddenError):
            await task_service.update_task(task.id, update_data, manager_user)

    @pytest.mark.asyncio
    async def test_delete_task_success(self, task_service, regular_user):
        """Test successful task deletion"""
        # Create task
        task_data = TaskCreate(title="To Delete", status="todo", priority="low")
        task = await task_service.create_task(task_data, regular_user)

        # Delete task
        result = await task_service.delete_task(task.id, regular_user)

        assert result is True

        # Verify task is deleted (should raise NotFoundError)
        with pytest.raises(NotFoundError):
            await task_service.get_task_by_id(task.id, regular_user)

    @pytest.mark.asyncio
    async def test_get_tasks_with_filters(self, task_service, regular_user):
        """Test task listing with filters"""
        # Create multiple tasks
        tasks_data = [
            TaskCreate(title="High Priority", status="todo", priority="high"),
            TaskCreate(title="Medium Priority", status="in_progress", priority="medium"),
            TaskCreate(title="Low Priority", status="done", priority="low"),
        ]

        for task_data in tasks_data:
            await task_service.create_task(task_data, regular_user)

        # Test status filter
        filters = TaskFilter(status="todo")
        result = await task_service.get_tasks(regular_user, filters)

        assert len(result.items) == 1
        assert result.items[0].status == "todo"

        # Test priority filter
        filters = TaskFilter(priority="high")
        result = await task_service.get_tasks(regular_user, filters)

        assert len(result.items) == 1
        assert result.items[0].priority == "high"

    @pytest.mark.asyncio
    async def test_get_tasks_pagination(self, task_service, regular_user):
        """Test task listing with pagination"""
        # Create multiple tasks
        for i in range(5):
            task_data = TaskCreate(
                title=f"Task {i}",
                status="todo",
                priority="low"
            )
            await task_service.create_task(task_data, regular_user)

        # Test pagination
        result = await task_service.get_tasks(
            regular_user, limit=2, offset=0
        )

        assert len(result.items) == 2
        assert result.total == 5
        assert result.has_next is True

        # Test second page
        result = await task_service.get_tasks(
            regular_user, limit=2, offset=2
        )

        assert len(result.items) == 2
        assert result.has_next is True

    @pytest.mark.asyncio
    async def test_assign_task_success(
        self,
        task_service,
        regular_user,
        manager_user
    ):
        """Test successful task assignment"""
        # Create task
        task_data = TaskCreate(title="To Assign", status="todo", priority="medium")
        task = await task_service.create_task(task_data, regular_user)

        # Assign task
        assigned_task = await task_service.assign_task(
            task.id, manager_user.id, regular_user
        )

        assert assigned_task.assignee_id == manager_user.id

    @pytest.mark.asyncio
    async def test_search_tasks(self, task_service, regular_user):
        """Test task search functionality"""
        # Create tasks with searchable content
        tasks_data = [
            TaskCreate(
                title="Bug fix in authentication",
                description="Fix login issues",
                status="todo",
                priority="high"
            ),
            TaskCreate(
                title="Feature development",
                description="Add new dashboard",
                status="todo",
                priority="medium"
            ),
        ]

        for task_data in tasks_data:
            await task_service.create_task(task_data, regular_user)

        # Search for "bug"
        result = await task_service.search_tasks("bug", regular_user)

        assert len(result.items) == 1
        assert "bug" in result.items[0].title.lower()
        assert result.items[0].relevance_score > 0
```

## Definition of Done
- [ ] Pytest configuration set up with fixtures
- [ ] Authentication service tests (15+ tests)
- [ ] User service tests (10+ tests)
- [ ] Task service tests (20+ tests)
- [ ] Project service tests (15+ tests)
- [ ] Service layer coverage >80%
- [ ] Edge cases and error conditions tested
- [ ] Mock fixtures for external dependencies
- [ ] Async test support configured
- [ ] Test database setup and cleanup

## Files to Create
- `tests/conftest.py`
- `tests/unit/test_auth_service.py`
- `tests/unit/test_user_service.py`
- `tests/unit/test_task_service.py`
- `tests/unit/test_project_service.py`
- `tests/unit/test_websocket_service.py`
- `tests/unit/test_file_storage.py`
- `tests/unit/test_cache_service.py`

## Testing Categories
### Happy Path Tests
- Valid input data
- Successful operations
- Expected return values

### Edge Case Tests
- Boundary conditions
- Empty/null inputs
- Maximum/minimum values

### Error Condition Tests
- Invalid input data
- Permission denied scenarios
- Resource not found cases
- Database constraint violations

### Security Tests
- Authentication bypass attempts
- Authorization violations
- Input validation bypasses
- SQL injection prevention

## Coverage Requirements
- **Service Layer**: >80% coverage
- **Core Business Logic**: >90% coverage
- **API Endpoints**: >75% coverage (integration tests)
- **Utility Functions**: >85% coverage

## Test Data Management
- Use factories for test data creation
- Implement proper test data cleanup
- Isolate tests from each other
- Use realistic test data scenarios
