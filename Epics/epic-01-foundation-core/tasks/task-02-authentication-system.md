# Task 02: Authentication System

**Epic:** Foundation & Core Features
**Timeline:** Days 3-4
**Estimated Effort:** 16 hours

## Description
Implement a complete JWT-based authentication system with user registration, login, token refresh, and role-based access control (RBAC).

## Acceptance Criteria

### Day 3: User Model & Core Services
- [ ] Create `features/auth/core/models.py` (User model):
  - [ ] User table with UUID primary key
  - [ ] Email and username fields (unique, indexed)
  - [ ] Hashed password storage
  - [ ] Role enum (admin, manager, user)
  - [ ] Active status and timestamps
- [ ] Create `features/auth/core/schemas.py`:
  - [ ] `UserCreate` schema for registration
  - [ ] `UserLogin` schema for authentication
  - [ ] `UserResponse` schema for API responses
  - [ ] `Token` schema for JWT tokens
  - [ ] `TokenData` schema for token payload
  - [ ] `RefreshToken` schema
- [ ] Implement `features/auth/core/services.py`:
  - [ ] `create_user()` - registration logic with validation
  - [ ] `authenticate_user()` - login validation
  - [ ] `create_access_token()` - JWT generation
  - [ ] `create_refresh_token()` - refresh token generation
  - [ ] `verify_token()` - token validation and decoding

### Day 4: Security & API Endpoints
- [ ] Set up `shared/security/auth.py`:
  - [ ] Password hashing utilities using bcrypt
  - [ ] JWT encoding/decoding functions
  - [ ] OAuth2PasswordBearer dependency
  - [ ] Token verification utilities
- [ ] Create `features/auth/v1/routers.py`:
  - [ ] `POST /api/v1/auth/register` - User registration
  - [ ] `POST /api/v1/auth/login` - User login with token response
  - [ ] `POST /api/v1/auth/refresh` - Refresh access token
- [ ] Create `features/auth/v1/dependencies.py`:
  - [ ] `get_current_user()` dependency
  - [ ] `get_current_active_user()` dependency
  - [ ] Role-based dependencies: `require_admin()`, `require_manager()`
- [ ] Create database migration for User table

## Technical Requirements

### User Model Schema
```python
class User(Base):
    __tablename__ = "users"

    id: UUID (primary key)
    email: str (unique, indexed)
    username: str (unique, indexed)
    hashed_password: str
    role: UserRole (enum: admin, manager, user)
    is_active: bool (default: True)
    created_at: datetime
    updated_at: datetime
```

### JWT Configuration
- **Algorithm**: HS256
- **Access Token Expiry**: 30 minutes
- **Refresh Token Expiry**: 7 days
- **Secret Key**: From environment variables

### API Endpoints Specification

#### POST /api/v1/auth/register
```json
Request:
{
  "email": "user@example.com",
  "username": "johndoe",
  "password": "securepassword123",
  "role": "user"
}

Response:
{
  "id": "uuid",
  "email": "user@example.com",
  "username": "johndoe",
  "role": "user",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z"
}
```

#### POST /api/v1/auth/login
```json
Request:
{
  "username": "johndoe",  // or email
  "password": "securepassword123"
}

Response:
{
  "access_token": "jwt_token_here",
  "refresh_token": "refresh_token_here",
  "token_type": "bearer",
  "expires_in": 1800
}
```

#### POST /api/v1/auth/refresh
```json
Request:
{
  "refresh_token": "refresh_token_here"
}

Response:
{
  "access_token": "new_jwt_token_here",
  "token_type": "bearer",
  "expires_in": 1800
}
```

### Security Features
- Password hashing with bcrypt (cost factor: 12)
- JWT tokens with proper expiration
- Refresh token rotation
- Input validation and sanitization
- Rate limiting on auth endpoints
- Secure password requirements

## Definition of Done
- [ ] User model created with proper relationships
- [ ] Database migration for users table applied
- [ ] All authentication endpoints working
- [ ] JWT token generation and validation functional
- [ ] Password hashing and verification working
- [ ] Role-based access control dependencies created
- [ ] Proper error handling for authentication failures
- [ ] Input validation for all schemas
- [ ] Unit tests for authentication services

## Files to Create
- `features/auth/core/models.py`
- `features/auth/core/schemas.py`
- `features/auth/core/services.py`
- `features/auth/v1/routers.py`
- `features/auth/v1/dependencies.py`
- `features/auth/v1/schemas.py`
- `shared/security/auth.py`
- `alembic/versions/001_create_users_table.py`

## Testing
- [ ] Test user registration with valid data
- [ ] Test user registration with duplicate email/username
- [ ] Test user login with correct credentials
- [ ] Test user login with incorrect credentials
- [ ] Test JWT token generation and validation
- [ ] Test refresh token functionality
- [ ] Test role-based access control
- [ ] Test password hashing and verification

## Error Handling
- [ ] Invalid credentials (401 Unauthorized)
- [ ] Duplicate email/username (409 Conflict)
- [ ] Invalid token (401 Unauthorized)
- [ ] Expired token (401 Unauthorized)
- [ ] Missing required fields (422 Unprocessable Entity)
- [ ] Weak password (400 Bad Request)

## Security Considerations
- Never store plain text passwords
- Use secure random secrets for JWT
- Implement proper token expiration
- Validate all input data
- Use HTTPS in production
- Implement rate limiting
- Log authentication attempts
