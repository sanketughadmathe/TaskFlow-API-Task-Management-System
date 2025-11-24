# Task 03: Tasks Feature Core CRUD

**Epic:** Foundation & Core Features
**Timeline:** Days 5-7
**Estimated Effort:** 24 hours

## Description
Implement complete CRUD operations for task management with proper role-based access control, filtering, pagination, and assignment functionality.

## Acceptance Criteria

### Day 5: Task Model & Schemas
- [ ] Create `features/tasks/core/models.py` (Task model):
  - [ ] Task table with UUID primary key
  - [ ] Title, description, status, priority fields
  - [ ] Foreign key relationships to User and Project
  - [ ] Due date and attachment URL fields
  - [ ] Timestamps for created_at and updated_at
- [ ] Create `features/tasks/core/schemas.py`:
  - [ ] `TaskCreate` schema for task creation
  - [ ] `TaskUpdate` schema for task updates (partial)
  - [ ] `TaskResponse` schema for API responses
  - [ ] `TaskFilter` schema for query parameters
  - [ ] `PaginatedTaskResponse` schema for paginated results
- [ ] Create database migration for Task table

### Day 6: Core Services & Business Logic
- [ ] Implement `features/tasks/core/services.py`:
  - [ ] `create_task()` - with ownership validation
  - [ ] `get_tasks()` - with filters (status, priority, assignee, project)
  - [ ] `get_task_by_id()` - with ownership/permission check
  - [ ] `update_task()` - with permission validation
  - [ ] `delete_task()` - soft delete with permission check
  - [ ] `assign_task()` - task assignment logic
- [ ] Implement filtering and pagination logic:
  - [ ] Status filtering (todo, in_progress, done, archived)
  - [ ] Priority filtering (low, medium, high, urgent)
  - [ ] Assignee filtering
  - [ ] Project filtering
  - [ ] Date range filtering
  - [ ] Pagination with limit/offset

### Day 7: API Endpoints & RBAC
- [ ] Create `features/tasks/v1/routers.py`:
  - [ ] `GET /api/v1/tasks` - List tasks (paginated, filtered)
  - [ ] `POST /api/v1/tasks` - Create new task
  - [ ] `GET /api/v1/tasks/{id}` - Get task by ID
  - [ ] `PATCH /api/v1/tasks/{id}` - Update task
  - [ ] `DELETE /api/v1/tasks/{id}` - Delete task
- [ ] Implement Role-Based Access Control (RBAC):
  - [ ] Users can only view/modify their own tasks (created or assigned)
  - [ ] Managers can view/modify tasks in their projects
  - [ ] Admins can view/modify all tasks
- [ ] Add proper error handling and validation

## Technical Requirements

### Task Model Schema
```python
class Task(Base):
    __tablename__ = "tasks"

    id: UUID (primary key)
    title: str (required, max 200 chars)
    description: str (optional, text)
    status: TaskStatus (enum: todo, in_progress, done, archived)
    priority: TaskPriority (enum: low, medium, high, urgent)
    project_id: UUID (foreign key, nullable)
    assignee_id: UUID (foreign key, nullable)
    creator_id: UUID (foreign key, required)
    due_date: datetime (nullable)
    attachment_url: str (nullable)
    created_at: datetime
    updated_at: datetime

    # Relationships
    creator: User
    assignee: User
    project: Project
```

### API Endpoints Specification

#### GET /api/v1/tasks
```
Query Parameters:
- status: TaskStatus (optional)
- priority: TaskPriority (optional)
- assignee_id: UUID (optional)
- project_id: UUID (optional)
- due_date_from: datetime (optional)
- due_date_to: datetime (optional)
- limit: int (default: 20, max: 100)
- offset: int (default: 0)

Response:
{
  "items": [TaskResponse],
  "total": int,
  "limit": int,
  "offset": int,
  "has_next": bool
}
```

#### POST /api/v1/tasks
```json
Request:
{
  "title": "Complete API documentation",
  "description": "Write comprehensive API docs",
  "status": "todo",
  "priority": "high",
  "project_id": "uuid-optional",
  "assignee_id": "uuid-optional",
  "due_date": "2024-01-15T10:00:00Z"
}

Response:
{
  "id": "uuid",
  "title": "Complete API documentation",
  "description": "Write comprehensive API docs",
  "status": "todo",
  "priority": "high",
  "project_id": "uuid",
  "assignee_id": "uuid",
  "creator_id": "uuid",
  "due_date": "2024-01-15T10:00:00Z",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

#### PATCH /api/v1/tasks/{id}
```json
Request (partial update):
{
  "status": "in_progress",
  "priority": "urgent"
}

Response: TaskResponse
```

### RBAC Implementation
```python
# Permission matrix
def can_access_task(user: User, task: Task, action: str) -> bool:
    if user.role == "admin":
        return True

    if action == "read":
        return (task.creator_id == user.id or
                task.assignee_id == user.id or
                (user.role == "manager" and task.project.owner_id == user.id))

    if action in ["update", "delete"]:
        return (task.creator_id == user.id or
                (user.role == "manager" and task.project.owner_id == user.id))

    return False
```

## Definition of Done
- [ ] Task model created with proper relationships
- [ ] Database migration for tasks table applied
- [ ] All CRUD endpoints working correctly
- [ ] Filtering and pagination implemented
- [ ] Role-based access control enforced
- [ ] Proper error handling for all scenarios
- [ ] Input validation for all schemas
- [ ] Task assignment functionality working
- [ ] Unit tests for all services
- [ ] Integration tests for all endpoints

## Files to Create
- `features/tasks/core/models.py`
- `features/tasks/core/schemas.py`
- `features/tasks/core/services.py`
- `features/tasks/v1/routers.py`
- `features/tasks/v1/schemas.py`
- `features/tasks/v1/dependencies.py`
- `alembic/versions/002_create_tasks_table.py`

## Testing
- [ ] Test task creation with valid data
- [ ] Test task creation with invalid data
- [ ] Test task retrieval with different filters
- [ ] Test pagination functionality
- [ ] Test task updates with partial data
- [ ] Test task deletion (soft delete)
- [ ] Test task assignment functionality
- [ ] Test RBAC for different user roles
- [ ] Test error scenarios (not found, unauthorized)

## Error Handling
- [ ] Task not found (404 Not Found)
- [ ] Unauthorized access (403 Forbidden)
- [ ] Invalid task data (422 Unprocessable Entity)
- [ ] Missing required fields (400 Bad Request)
- [ ] Invalid UUID format (400 Bad Request)
- [ ] Database constraints violations (409 Conflict)

## Performance Considerations
- [ ] Add database indexes on frequently queried fields
- [ ] Implement efficient pagination
- [ ] Optimize queries with proper joins
- [ ] Add query result caching for read operations
- [ ] Use database connection pooling

## Business Rules
- [ ] Task title is required and cannot be empty
- [ ] Only active users can be assigned to tasks
- [ ] Tasks can only be assigned to users in the same project (if project specified)
- [ ] Due dates cannot be in the past
- [ ] Task status transitions must be valid
- [ ] Deleted tasks are soft-deleted (archived status)
