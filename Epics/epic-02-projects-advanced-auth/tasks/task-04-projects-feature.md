# Task 04: Projects Feature

**Epic:** Projects & Advanced Auth
**Timeline:** Days 8-9
**Estimated Effort:** 16 hours

## Description
Implement complete project management functionality including CRUD operations, project-task relationships, and proper access control for project ownership and collaboration.

## Acceptance Criteria

### Day 8: Project Model & Core Services
- [ ] Create `features/projects/core/models.py` (Project model):
  - [ ] Project table with UUID primary key
  - [ ] Name (unique), description, owner_id fields
  - [ ] Active status and timestamps
  - [ ] Relationship with tasks and users
- [ ] Create `features/projects/core/schemas.py`:
  - [ ] `ProjectCreate` schema for project creation
  - [ ] `ProjectUpdate` schema for project updates
  - [ ] `ProjectResponse` schema for API responses
  - [ ] `ProjectWithTasks` schema (includes task list)
  - [ ] `ProjectFilter` schema for query parameters
- [ ] Create database migration for Project table
- [ ] Update Task model to include project relationship

### Day 9: Services & API Endpoints
- [ ] Implement `features/projects/core/services.py`:
  - [ ] `create_project()` - with ownership assignment
  - [ ] `get_projects()` - filtered by user access permissions
  - [ ] `get_project_by_id()` - with tasks included
  - [ ] `update_project()` - with ownership validation
  - [ ] `delete_project()` - with cascade considerations
  - [ ] `add_project_member()` - for collaboration
  - [ ] `remove_project_member()` - member management
- [ ] Create `features/projects/v1/routers.py`:
  - [ ] `GET /api/v1/projects` - List accessible projects
  - [ ] `POST /api/v1/projects` - Create new project
  - [ ] `GET /api/v1/projects/{id}` - Get project with tasks
  - [ ] `PATCH /api/v1/projects/{id}` - Update project
  - [ ] `DELETE /api/v1/projects/{id}` - Delete project

## Technical Requirements

### Project Model Schema
```python
class Project(Base):
    __tablename__ = "projects"

    id: UUID (primary key)
    name: str (required, unique, max 100 chars)
    description: str (optional, text)
    owner_id: UUID (foreign key, required)
    is_active: bool (default: True)
    created_at: datetime
    updated_at: datetime

    # Relationships
    owner: User
    tasks: List[Task]
    members: List[User] (many-to-many through association table)
```

### Project Members Association Table
```python
class ProjectMember(Base):
    __tablename__ = "project_members"

    project_id: UUID (foreign key, primary key)
    user_id: UUID (foreign key, primary key)
    role: ProjectRole (enum: member, collaborator)
    added_at: datetime
    added_by: UUID (foreign key)
```

### API Endpoints Specification

#### GET /api/v1/projects
```
Query Parameters:
- is_active: bool (optional, default: true)
- owner_id: UUID (optional, admin only)
- limit: int (default: 20, max: 100)
- offset: int (default: 0)

Response:
{
  "items": [ProjectResponse],
  "total": int,
  "limit": int,
  "offset": int,
  "has_next": bool
}
```

#### POST /api/v1/projects
```json
Request:
{
  "name": "TaskFlow Mobile App",
  "description": "Mobile application for TaskFlow"
}

Response:
{
  "id": "uuid",
  "name": "TaskFlow Mobile App",
  "description": "Mobile application for TaskFlow",
  "owner_id": "uuid",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z",
  "owner": {
    "id": "uuid",
    "username": "johndoe",
    "email": "john@example.com"
  }
}
```

#### GET /api/v1/projects/{id}
```json
Response:
{
  "id": "uuid",
  "name": "TaskFlow Mobile App",
  "description": "Mobile application for TaskFlow",
  "owner_id": "uuid",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z",
  "owner": {UserResponse},
  "tasks": [TaskResponse],
  "members": [UserResponse],
  "task_counts": {
    "total": 15,
    "todo": 5,
    "in_progress": 7,
    "done": 3
  }
}
```

### Access Control Rules
```python
def can_access_project(user: User, project: Project, action: str) -> bool:
    if user.role == "admin":
        return True

    if action == "read":
        return (project.owner_id == user.id or
                user in project.members)

    if action in ["update", "delete"]:
        return (project.owner_id == user.id or
                user.role == "admin")

    if action == "create":
        return user.role in ["manager", "admin"]

    return False
```

## Definition of Done
- [ ] Project model created with proper relationships
- [ ] Database migration for projects table applied
- [ ] Project-task relationship established
- [ ] All CRUD endpoints working correctly
- [ ] Project membership functionality implemented
- [ ] Role-based access control enforced
- [ ] Proper error handling for all scenarios
- [ ] Input validation for all schemas
- [ ] Unit tests for all services
- [ ] Integration tests for all endpoints

## Files to Create
- `features/projects/core/models.py`
- `features/projects/core/schemas.py`
- `features/projects/core/services.py`
- `features/projects/v1/routers.py`
- `features/projects/v1/schemas.py`
- `features/projects/v1/dependencies.py`
- `alembic/versions/003_create_projects_table.py`
- `alembic/versions/004_create_project_members_table.py`

## Testing
- [ ] Test project creation by managers and admins
- [ ] Test project creation rejection for regular users
- [ ] Test project retrieval with proper access control
- [ ] Test project updates by owners and admins
- [ ] Test project deletion with cascade effects
- [ ] Test project membership management
- [ ] Test project-task relationships
- [ ] Test error scenarios (not found, unauthorized)

## Error Handling
- [ ] Project not found (404 Not Found)
- [ ] Unauthorized access (403 Forbidden)
- [ ] Duplicate project name (409 Conflict)
- [ ] Invalid project data (422 Unprocessable Entity)
- [ ] Cannot delete project with active tasks (409 Conflict)
- [ ] Member already exists (409 Conflict)

## Business Rules
- [ ] Project names must be unique across the system
- [ ] Only managers and admins can create projects
- [ ] Project owners can manage their projects
- [ ] Admins can manage all projects
- [ ] Projects with active tasks cannot be deleted
- [ ] Project members can view and create tasks in the project
- [ ] Soft delete for projects (set is_active = false)

## Performance Considerations
- [ ] Add database indexes on project name and owner_id
- [ ] Optimize project-task queries with proper joins
- [ ] Implement efficient member lookup
- [ ] Cache project access permissions
- [ ] Use pagination for project lists
