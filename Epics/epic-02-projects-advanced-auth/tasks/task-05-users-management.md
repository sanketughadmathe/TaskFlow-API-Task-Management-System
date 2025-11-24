# Task 05: Users Management

**Epic:** Projects & Advanced Auth
**Timeline:** Days 10-11
**Estimated Effort:** 16 hours

## Description
Implement comprehensive user management functionality for administrators, including user listing, profile management, user activation/deactivation, and self-service profile updates.

## Acceptance Criteria

### Day 10: User Services & Core Logic
- [ ] Implement `features/users/core/services.py`:
  - [ ] `get_users()` - admin only, with filtering and pagination
  - [ ] `get_user_by_id()` - with proper access control
  - [ ] `update_user()` - self or admin access
  - [ ] `deactivate_user()` - admin only, soft delete
  - [ ] `reactivate_user()` - admin only
  - [ ] `change_user_role()` - admin only
  - [ ] `get_user_statistics()` - admin dashboard data
- [ ] Create `features/users/core/schemas.py`:
  - [ ] `UserUpdate` schema for profile updates
  - [ ] `UserListResponse` schema for admin user listing
  - [ ] `UserStatistics` schema for dashboard data
  - [ ] `UserFilter` schema for admin filtering
  - [ ] `PasswordChange` schema for password updates

### Day 11: API Endpoints & Admin Features
- [ ] Create `features/users/v1/routers.py`:
  - [ ] `GET /api/v1/users` - List all users (admin only)
  - [ ] `GET /api/v1/users/{id}` - Get user by ID
  - [ ] `GET /api/v1/users/me` - Get current user profile
  - [ ] `PATCH /api/v1/users/{id}` - Update user profile
  - [ ] `DELETE /api/v1/users/{id}` - Deactivate user (admin only)
  - [ ] `POST /api/v1/users/{id}/reactivate` - Reactivate user (admin only)
  - [ ] `PATCH /api/v1/users/me/password` - Change own password
- [ ] Implement admin-specific features:
  - [ ] User role management
  - [ ] Bulk user operations
  - [ ] User activity statistics
  - [ ] Account status management

## Technical Requirements

### User Management Services
```python
class UserService:
    async def get_users(
        self,
        current_user: User,
        filters: UserFilter,
        limit: int = 20,
        offset: int = 0
    ) -> PaginatedResponse[UserListResponse]:
        # Admin only - list all users with filtering

    async def update_user(
        self,
        user_id: UUID,
        user_update: UserUpdate,
        current_user: User
    ) -> UserResponse:
        # Self or admin can update

    async def deactivate_user(
        self,
        user_id: UUID,
        current_user: User
    ) -> UserResponse:
        # Admin only - soft delete user
```

### API Endpoints Specification

#### GET /api/v1/users (Admin Only)
```
Query Parameters:
- role: UserRole (optional)
- is_active: bool (optional)
- search: str (optional, search in username/email)
- created_from: datetime (optional)
- created_to: datetime (optional)
- limit: int (default: 20, max: 100)
- offset: int (default: 0)

Response:
{
  "items": [
    {
      "id": "uuid",
      "username": "johndoe",
      "email": "john@example.com",
      "role": "user",
      "is_active": true,
      "created_at": "2024-01-01T00:00:00Z",
      "last_login": "2024-01-15T10:30:00Z",
      "task_count": 15,
      "project_count": 3
    }
  ],
  "total": 150,
  "limit": 20,
  "offset": 0,
  "has_next": true
}
```

#### GET /api/v1/users/me
```json
Response:
{
  "id": "uuid",
  "username": "johndoe",
  "email": "john@example.com",
  "role": "user",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z",
  "profile": {
    "first_name": "John",
    "last_name": "Doe",
    "avatar_url": "https://example.com/avatar.jpg",
    "timezone": "UTC",
    "preferences": {
      "email_notifications": true,
      "theme": "light"
    }
  },
  "statistics": {
    "total_tasks": 25,
    "completed_tasks": 18,
    "projects_owned": 2,
    "projects_member": 5
  }
}
```

#### PATCH /api/v1/users/{id}
```json
Request:
{
  "username": "johnsmith",
  "email": "johnsmith@example.com",
  "profile": {
    "first_name": "John",
    "last_name": "Smith",
    "timezone": "America/New_York"
  },
  "preferences": {
    "email_notifications": false,
    "theme": "dark"
  }
}

Response: UserResponse
```

#### PATCH /api/v1/users/me/password
```json
Request:
{
  "current_password": "oldpassword123",
  "new_password": "newpassword456"
}

Response:
{
  "message": "Password updated successfully"
}
```

### Extended User Model
```python
class UserProfile(Base):
    __tablename__ = "user_profiles"

    user_id: UUID (foreign key, primary key)
    first_name: str (optional)
    last_name: str (optional)
    avatar_url: str (optional)
    timezone: str (default: "UTC")
    preferences: dict (JSONB)

class User(Base):
    # ... existing fields ...
    last_login: datetime (nullable)
    profile: UserProfile (one-to-one relationship)
```

### Access Control Rules
```python
def can_manage_user(current_user: User, target_user: User, action: str) -> bool:
    if current_user.role == "admin":
        return True

    if action in ["read", "update"] and current_user.id == target_user.id:
        return True

    if action == "list_all":
        return current_user.role == "admin"

    return False
```

## Definition of Done
- [ ] User management services implemented
- [ ] All user management endpoints working
- [ ] Admin-only endpoints properly secured
- [ ] Self-service profile updates functional
- [ ] Password change functionality working
- [ ] User statistics and filtering implemented
- [ ] Proper error handling for all scenarios
- [ ] Input validation for all schemas
- [ ] Unit tests for all services
- [ ] Integration tests for all endpoints

## Files to Create
- `features/users/core/services.py`
- `features/users/core/schemas.py`
- `features/users/v1/routers.py`
- `features/users/v1/schemas.py`
- `features/users/v1/dependencies.py`
- `alembic/versions/005_create_user_profiles_table.py`

## Testing
- [ ] Test user listing by admin
- [ ] Test user listing rejection for non-admin
- [ ] Test user profile retrieval (self and admin)
- [ ] Test user profile updates (self and admin)
- [ ] Test password change functionality
- [ ] Test user deactivation/reactivation (admin only)
- [ ] Test role change functionality (admin only)
- [ ] Test user statistics calculation
- [ ] Test filtering and pagination
- [ ] Test error scenarios (not found, unauthorized)

## Error Handling
- [ ] User not found (404 Not Found)
- [ ] Unauthorized access (403 Forbidden)
- [ ] Invalid password (400 Bad Request)
- [ ] Duplicate email/username (409 Conflict)
- [ ] Cannot deactivate self (400 Bad Request)
- [ ] Cannot change own role (400 Bad Request)
- [ ] Invalid user data (422 Unprocessable Entity)

## Business Rules
- [ ] Users can update their own profile information
- [ ] Users can change their own password
- [ ] Only admins can view all users
- [ ] Only admins can deactivate/reactivate users
- [ ] Only admins can change user roles
- [ ] Users cannot deactivate themselves
- [ ] Users cannot change their own role
- [ ] Deactivated users cannot login
- [ ] Email addresses must remain unique

## Security Considerations
- [ ] Validate current password before allowing changes
- [ ] Hash new passwords with bcrypt
- [ ] Log all administrative actions
- [ ] Sanitize user input data
- [ ] Implement rate limiting on password changes
- [ ] Audit trail for user management actions
