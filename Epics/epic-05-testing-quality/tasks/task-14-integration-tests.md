# Task 14: Integration Tests

**Epic:** Testing & Quality
**Timeline:** Days 31-32
**Estimated Effort:** 16 hours

## Description
Create comprehensive integration tests for all API endpoints, testing full request/response cycles, authentication flows, and cross-service interactions to achieve >75% overall coverage.

## Acceptance Criteria

### Day 31: Authentication & User Endpoint Tests
- [ ] Write integration tests for authentication endpoints (`tests/integration/test_auth_endpoints.py`):
  - [ ] User registration flow (valid/invalid data)
  - [ ] User login flow (correct/incorrect credentials)
  - [ ] Token refresh functionality
  - [ ] Authentication middleware testing
  - [ ] Rate limiting on auth endpoints
- [ ] Write integration tests for user endpoints (`tests/integration/test_user_endpoints.py`):
  - [ ] User profile retrieval (self and admin)
  - [ ] User profile updates (self and admin)
  - [ ] User listing (admin only)
  - [ ] User deactivation/reactivation (admin only)
  - [ ] Password change functionality
  - [ ] Permission-based access control

### Day 32: Task & Project Endpoint Tests
- [ ] Write integration tests for task endpoints (`tests/integration/test_task_endpoints.py`):
  - [ ] Task CRUD operations with proper authentication
  - [ ] Task filtering and pagination
  - [ ] Task assignment and permission checks
  - [ ] Task search functionality
  - [ ] File attachment operations
  - [ ] WebSocket event broadcasting
- [ ] Write integration tests for project endpoints (`tests/integration/test_project_endpoints.py`):
  - [ ] Project CRUD operations with role-based access
  - [ ] Project membership management
  - [ ] Project-task relationships
  - [ ] Project statistics and analytics
  - [ ] Cross-service integration testing
- [ ] Achieve >75% overall test coverage:
  - [ ] Run full test suite with coverage analysis
  - [ ] Identify and test uncovered integration paths
  - [ ] Test error responses and status codes

## Technical Requirements

### Integration Test Configuration
```python
# tests/integration/conftest.py
import pytest
from httpx import AsyncClient
from typing import Dict, Any
from tests.conftest import client, db_session, admin_user, manager_user, regular_user

@pytest.fixture
async def auth_headers(client: AsyncClient, regular_user) -> Dict[str, str]:
    """Get authentication headers for regular user"""
    login_data = {
        "username": regular_user.username,
        "password": "testpassword123"
    }

    response = await client.post("/api/v1/auth/login", json=login_data)
    assert response.status_code == 200

    token_data = response.json()
    return {"Authorization": f"Bearer {token_data['access_token']}"}

@pytest.fixture
async def admin_headers(client: AsyncClient, admin_user) -> Dict[str, str]:
    """Get authentication headers for admin user"""
    login_data = {
        "username": admin_user.username,
        "password": "testpassword123"
    }

    response = await client.post("/api/v1/auth/login", json=login_data)
    assert response.status_code == 200

    token_data = response.json()
    return {"Authorization": f"Bearer {token_data['access_token']}"}

@pytest.fixture
async def manager_headers(client: AsyncClient, manager_user) -> Dict[str, str]:
    """Get authentication headers for manager user"""
    login_data = {
        "username": manager_user.username,
        "password": "testpassword123"
    }

    response = await client.post("/api/v1/auth/login", json=login_data)
    assert response.status_code == 200

    token_data = response.json()
    return {"Authorization": f"Bearer {token_data['access_token']}"}

@pytest.fixture
async def sample_project(client: AsyncClient, manager_headers):
    """Create a sample project for testing"""
    project_data = {
        "name": "Test Project",
        "description": "A project for testing"
    }

    response = await client.post(
        "/api/v1/projects",
        json=project_data,
        headers=manager_headers
    )
    assert response.status_code == 201

    return response.json()

@pytest.fixture
async def sample_task(client: AsyncClient, auth_headers, sample_project):
    """Create a sample task for testing"""
    task_data = {
        "title": "Test Task",
        "description": "A task for testing",
        "status": "todo",
        "priority": "medium",
        "project_id": sample_project["id"]
    }

    response = await client.post(
        "/api/v1/tasks",
        json=task_data,
        headers=auth_headers
    )
    assert response.status_code == 201

    return response.json()
```

### Authentication Endpoint Tests
```python
# tests/integration/test_auth_endpoints.py
import pytest
from httpx import AsyncClient

class TestAuthEndpoints:

    @pytest.mark.asyncio
    async def test_register_success(self, client: AsyncClient):
        """Test successful user registration"""
        user_data = {
            "email": "newuser@test.com",
            "username": "newuser",
            "password": "securepassword123",
            "role": "user"
        }

        response = await client.post("/api/v1/auth/register", json=user_data)

        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "newuser@test.com"
        assert data["username"] == "newuser"
        assert data["role"] == "user"
        assert data["is_active"] is True
        assert "id" in data
        assert "hashed_password" not in data  # Should not expose password

    @pytest.mark.asyncio
    async def test_register_duplicate_email(self, client: AsyncClient, regular_user):
        """Test registration with duplicate email"""
        user_data = {
            "email": regular_user.email,
            "username": "differentusername",
            "password": "securepassword123",
            "role": "user"
        }

        response = await client.post("/api/v1/auth/register", json=user_data)

        assert response.status_code == 409
        data = response.json()
        assert "email already exists" in data["detail"].lower()

    @pytest.mark.asyncio
    async def test_register_invalid_data(self, client: AsyncClient):
        """Test registration with invalid data"""
        user_data = {
            "email": "invalid-email",  # Invalid email format
            "username": "",  # Empty username
            "password": "123",  # Too short password
            "role": "invalid_role"  # Invalid role
        }

        response = await client.post("/api/v1/auth/register", json=user_data)

        assert response.status_code == 422
        data = response.json()
        assert "detail" in data

    @pytest.mark.asyncio
    async def test_login_success(self, client: AsyncClient, regular_user):
        """Test successful login"""
        login_data = {
            "username": regular_user.username,
            "password": "testpassword123"
        }

        response = await client.post("/api/v1/auth/login", json=login_data)

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
        assert "expires_in" in data

    @pytest.mark.asyncio
    async def test_login_wrong_password(self, client: AsyncClient, regular_user):
        """Test login with wrong password"""
        login_data = {
            "username": regular_user.username,
            "password": "wrongpassword"
        }

        response = await client.post("/api/v1/auth/login", json=login_data)

        assert response.status_code == 401
        data = response.json()
        assert "detail" in data

    @pytest.mark.asyncio
    async def test_login_nonexistent_user(self, client: AsyncClient):
        """Test login with non-existent user"""
        login_data = {
            "username": "nonexistent",
            "password": "password"
        }

        response = await client.post("/api/v1/auth/login", json=login_data)

        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_refresh_token_success(self, client: AsyncClient, regular_user):
        """Test successful token refresh"""
        # First, login to get tokens
        login_data = {
            "username": regular_user.username,
            "password": "testpassword123"
        }

        login_response = await client.post("/api/v1/auth/login", json=login_data)
        assert login_response.status_code == 200

        tokens = login_response.json()
        refresh_data = {"refresh_token": tokens["refresh_token"]}

        # Refresh the token
        response = await client.post("/api/v1/auth/refresh", json=refresh_data)

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    @pytest.mark.asyncio
    async def test_refresh_token_invalid(self, client: AsyncClient):
        """Test token refresh with invalid token"""
        refresh_data = {"refresh_token": "invalid.refresh.token"}

        response = await client.post("/api/v1/auth/refresh", json=refresh_data)

        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_auth_rate_limiting(self, client: AsyncClient):
        """Test rate limiting on authentication endpoints"""
        login_data = {
            "username": "nonexistent",
            "password": "password"
        }

        # Make multiple requests to trigger rate limit
        responses = []
        for _ in range(10):  # Assuming rate limit is 5 per minute
            response = await client.post("/api/v1/auth/login", json=login_data)
            responses.append(response)

        # Check that some requests are rate limited
        rate_limited = [r for r in responses if r.status_code == 429]
        assert len(rate_limited) > 0

        # Check rate limit headers
        last_response = responses[-1]
        if last_response.status_code == 429:
            assert "X-RateLimit-Limit" in last_response.headers
            assert "X-RateLimit-Remaining" in last_response.headers
            assert "Retry-After" in last_response.headers
```

### Task Endpoint Tests
```python
# tests/integration/test_task_endpoints.py
import pytest
from httpx import AsyncClient
from uuid import uuid4

class TestTaskEndpoints:

    @pytest.mark.asyncio
    async def test_create_task_success(
        self,
        client: AsyncClient,
        auth_headers,
        sample_project
    ):
        """Test successful task creation"""
        task_data = {
            "title": "New Task",
            "description": "Task description",
            "status": "todo",
            "priority": "high",
            "project_id": sample_project["id"]
        }

        response = await client.post(
            "/api/v1/tasks",
            json=task_data,
            headers=auth_headers
        )

        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "New Task"
        assert data["description"] == "Task description"
        assert data["status"] == "todo"
        assert data["priority"] == "high"
        assert data["project_id"] == sample_project["id"]
        assert "id" in data
        assert "created_at" in data

    @pytest.mark.asyncio
    async def test_create_task_unauthorized(self, client: AsyncClient):
        """Test task creation without authentication"""
        task_data = {
            "title": "Unauthorized Task",
            "status": "todo",
            "priority": "low"
        }

        response = await client.post("/api/v1/tasks", json=task_data)

        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_create_task_invalid_data(self, client: AsyncClient, auth_headers):
        """Test task creation with invalid data"""
        task_data = {
            "title": "",  # Empty title
            "status": "invalid_status",  # Invalid status
            "priority": "invalid_priority"  # Invalid priority
        }

        response = await client.post(
            "/api/v1/tasks",
            json=task_data,
            headers=auth_headers
        )

        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_get_tasks_success(
        self,
        client: AsyncClient,
        auth_headers,
        sample_task
    ):
        """Test successful task listing"""
        response = await client.get("/api/v1/tasks", headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert "limit" in data
        assert "offset" in data
        assert "has_next" in data
        assert len(data["items"]) >= 1

    @pytest.mark.asyncio
    async def test_get_tasks_with_filters(
        self,
        client: AsyncClient,
        auth_headers,
        sample_task
    ):
        """Test task listing with filters"""
        # Test status filter
        response = await client.get(
            "/api/v1/tasks?status=todo",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        for task in data["items"]:
            assert task["status"] == "todo"

        # Test priority filter
        response = await client.get(
            "/api/v1/tasks?priority=medium",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        for task in data["items"]:
            assert task["priority"] == "medium"

    @pytest.mark.asyncio
    async def test_get_tasks_pagination(
        self,
        client: AsyncClient,
        auth_headers
    ):
        """Test task listing with pagination"""
        # Create multiple tasks
        for i in range(5):
            task_data = {
                "title": f"Task {i}",
                "status": "todo",
                "priority": "low"
            }
            await client.post(
                "/api/v1/tasks",
                json=task_data,
                headers=auth_headers
            )

        # Test first page
        response = await client.get(
            "/api/v1/tasks?limit=2&offset=0",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 2
        assert data["has_next"] is True

        # Test second page
        response = await client.get(
            "/api/v1/tasks?limit=2&offset=2",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) <= 2

    @pytest.mark.asyncio
    async def test_get_task_by_id_success(
        self,
        client: AsyncClient,
        auth_headers,
        sample_task
    ):
        """Test successful task retrieval by ID"""
        task_id = sample_task["id"]

        response = await client.get(
            f"/api/v1/tasks/{task_id}",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == task_id
        assert data["title"] == sample_task["title"]

    @pytest.mark.asyncio
    async def test_get_task_by_id_not_found(
        self,
        client: AsyncClient,
        auth_headers
    ):
        """Test task retrieval with non-existent ID"""
        non_existent_id = str(uuid4())

        response = await client.get(
            f"/api/v1/tasks/{non_existent_id}",
            headers=auth_headers
        )

        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_update_task_success(
        self,
        client: AsyncClient,
        auth_headers,
        sample_task
    ):
        """Test successful task update"""
        task_id = sample_task["id"]
        update_data = {
            "title": "Updated Task Title",
            "status": "in_progress",
            "priority": "urgent"
        }

        response = await client.patch(
            f"/api/v1/tasks/{task_id}",
            json=update_data,
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated Task Title"
        assert data["status"] == "in_progress"
        assert data["priority"] == "urgent"

    @pytest.mark.asyncio
    async def test_update_task_permission_denied(
        self,
        client: AsyncClient,
        manager_headers,
        sample_task
    ):
        """Test task update with insufficient permissions"""
        task_id = sample_task["id"]
        update_data = {"title": "Hacked Title"}

        response = await client.patch(
            f"/api/v1/tasks/{task_id}",
            json=update_data,
            headers=manager_headers
        )

        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_delete_task_success(
        self,
        client: AsyncClient,
        auth_headers,
        sample_task
    ):
        """Test successful task deletion"""
        task_id = sample_task["id"]

        response = await client.delete(
            f"/api/v1/tasks/{task_id}",
            headers=auth_headers
        )

        assert response.status_code == 200

        # Verify task is deleted
        get_response = await client.get(
            f"/api/v1/tasks/{task_id}",
            headers=auth_headers
        )
        assert get_response.status_code == 404

    @pytest.mark.asyncio
    async def test_search_tasks_success(
        self,
        client: AsyncClient,
        auth_headers
    ):
        """Test task search functionality"""
        # Create tasks with searchable content
        tasks_data = [
            {
                "title": "Bug fix in authentication system",
                "description": "Fix critical login issues",
                "status": "todo",
                "priority": "high"
            },
            {
                "title": "Feature development",
                "description": "Add new dashboard functionality",
                "status": "todo",
                "priority": "medium"
            }
        ]

        for task_data in tasks_data:
            await client.post(
                "/api/v1/tasks",
                json=task_data,
                headers=auth_headers
            )

        # Search for "bug"
        response = await client.get(
            "/api/v1/tasks/search?q=bug",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) >= 1

        # Verify search results contain the query term
        found_bug_task = False
        for task in data["items"]:
            if "bug" in task["title"].lower() or "bug" in task.get("highlight", "").lower():
                found_bug_task = True
                assert "relevance_score" in task
                assert task["relevance_score"] > 0

        assert found_bug_task

    @pytest.mark.asyncio
    async def test_task_assignment_flow(
        self,
        client: AsyncClient,
        auth_headers,
        manager_headers,
        sample_task,
        manager_user
    ):
        """Test complete task assignment flow"""
        task_id = sample_task["id"]

        # Assign task to manager
        update_data = {"assignee_id": manager_user.id}

        response = await client.patch(
            f"/api/v1/tasks/{task_id}",
            json=update_data,
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["assignee_id"] == str(manager_user.id)

        # Verify manager can now access the task
        response = await client.get(
            f"/api/v1/tasks/{task_id}",
            headers=manager_headers
        )

        assert response.status_code == 200
```

## Definition of Done
- [ ] Authentication endpoint integration tests
- [ ] User endpoint integration tests
- [ ] Task endpoint integration tests
- [ ] Project endpoint integration tests
- [ ] Full request/response cycle testing
- [ ] Authentication and authorization flow testing
- [ ] Pagination and filtering testing
- [ ] Error response and status code testing
- [ ] Cross-service integration testing
- [ ] Overall test coverage >75%

## Files to Create
- `tests/integration/conftest.py`
- `tests/integration/test_auth_endpoints.py`
- `tests/integration/test_user_endpoints.py`
- `tests/integration/test_task_endpoints.py`
- `tests/integration/test_project_endpoints.py`
- `tests/integration/test_websocket_endpoints.py`
- `tests/integration/test_file_upload_endpoints.py`

## Integration Test Categories
### Authentication Flow Tests
- Registration process
- Login/logout flow
- Token refresh mechanism
- Rate limiting behavior

### CRUD Operation Tests
- Create operations with validation
- Read operations with permissions
- Update operations with authorization
- Delete operations with cleanup

### Cross-Service Tests
- Task-project relationships
- User-task assignments
- Project membership management
- WebSocket event broadcasting

### Error Handling Tests
- 400 Bad Request scenarios
- 401 Unauthorized access
- 403 Forbidden operations
- 404 Not Found resources
- 409 Conflict situations
- 422 Validation errors
- 429 Rate Limit Exceeded
- 500 Internal Server Errors

## Test Data Scenarios
- Valid and invalid input combinations
- Edge cases and boundary conditions
- Permission-based access patterns
- Multi-user interaction scenarios
- Concurrent operation handling
