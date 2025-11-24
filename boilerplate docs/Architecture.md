# Architecture Documentation

## Overview

This project follows a **feature-based architecture** with **API versioning** support. The architecture is designed to be scalable, maintainable, and allows for easy API evolution.

## Core Principles

### 1. Feature Isolation

Each feature is completely isolated from other features:
- No cross-feature imports
- Self-contained business logic
- Independent testing

**Example:**
```python
# ❌ BAD: Cross-feature import
from features.users.core.services import UserService

# ✅ GOOD: Use dependency injection or events
```

### 2. Versioning Strategy

API versions are treated as separate implementations:
- Each version (v1, v2, v3) is isolated
- Versions share common core business logic
- No cross-version imports allowed

**Benefits:**
- Safe deprecation of old versions
- Progressive feature rollout
- Backward compatibility

### 3. Shared Core Logic

Common business logic lives in the `core/` directory:
```
features/products/
├── core/              # Shared between versions
│   ├── models.py      # Database models
│   ├── services.py    # Business logic
│   └── schemas.py     # Base schemas
├── v1/                # Version 1 specific
├── v2/                # Version 2 specific
```

## Layer Architecture

```
┌─────────────────────────────────────┐
│         Router Layer (v1/v2)        │  ← API endpoints, validation
├─────────────────────────────────────┤
│         Service Layer (core)        │  ← Business logic
├─────────────────────────────────────┤
│      Repository/Model Layer         │  ← Data access
├─────────────────────────────────────┤
│         Database Layer              │  ← PostgreSQL
└─────────────────────────────────────┘
```

### Router Layer (v1/v2)
- **Responsibility**: HTTP handling, request validation, response formatting
- **Location**: `features/[feature]/v1/routers.py`, `features/[feature]/v2/routers.py`
- **Can import from**: Core services, shared utilities

### Service Layer (core)
- **Responsibility**: Business logic, data transformation
- **Location**: `features/[feature]/core/services.py`
- **Can import from**: Models, shared utilities

### Model Layer
- **Responsibility**: Data models, database schema
- **Location**: `features/[feature]/core/models.py`
- **Can import from**: Base classes from shared

## Dependency Flow

```
Routers (v1/v2)
    ↓ imports
Core Services
    ↓ imports
Models
    ↓ uses
Database Session (shared)
```

**Key Rule**: Dependencies flow downward. Lower layers never import from higher layers.

## Version Evolution Example

### Scenario: Adding pagination to products API

**V1 Implementation** (Simple list):
```python
# features/products/v1/routers.py
@router.get("/products")
async def get_products(session: AsyncSession = Depends(get_db)):
    products = await product_service.get_products(session)
    return products  # Returns: List[Product]
```

**V2 Implementation** (Paginated):
```python
# features/products/v2/routers.py
@router.get("/products")
async def get_products(
    page: int = 1,
    page_size: int = 10,
    session: AsyncSession = Depends(get_db)
):
    products = await product_service.get_products(session, skip, limit)
    total = await product_service.count_products(session)

    return PaginatedResponse(
        items=products,
        metadata={"page": page, "total": total, ...}
    )
```

**Core Service** (Shared):
```python
# features/products/core/services.py
class ProductService:
    async def get_products(self, session, skip=0, limit=100):
        # Works for both v1 and v2
        return await session.execute(select(Product)...)
```

## Adding a New Version (v3)

1. **Create version directory**:
   ```bash
   mkdir features/products/v3
   ```

2. **Implement v3 specific logic**:
   ```python
   # features/products/v3/routers.py
   from features.products.core.services import ProductService
   ```

3. **Register in API router**:
   ```python
   # app/api.py
   v3_router = APIRouter(prefix="/v3")
   v3_router.include_router(products_v3_router)
   api_router.include_router(v3_router)
   ```

## Shared Components

### Database (`shared/database/`)
- Session management
- Connection pooling
- Base model class

### Security (`shared/security/`)
- JWT token generation/validation
- Password hashing
- Authentication dependencies

### Middleware (`shared/middleware/`)
- Error handling
- Request logging
- CORS configuration

### Configuration (`shared/config.py`)
- Environment variables
- Settings management
- Feature flags

## Testing Strategy

### Unit Tests
Test individual components in isolation:
```python
# Test service without database
async def test_product_service():
    service = ProductService()
    # Mock database session
    ...
```

### Integration Tests
Test API endpoints with real database:
```python
# Test v1 endpoint
async def test_get_products_v1(client):
    response = await client.get("/api/v1/products")
    assert response.status_code == 200
```

### Version Compatibility Tests
Ensure v1 remains stable while v2 evolves:
```python
async def test_v1_v2_consistency(client):
    # Both versions should return same core data
    v1_response = await client.get("/api/v1/products/1")
    v2_response = await client.get("/api/v2/products/1")
    assert v1_response.json()["id"] == v2_response.json()["items"][0]["id"]
```

## Migration Path

### Deprecating Old Versions

1. **Announce deprecation** (3-6 months ahead)
2. **Add deprecation warnings** in v1 responses:
   ```python
   headers={"X-API-Deprecated": "Use /v2/products instead"}
   ```
3. **Monitor usage** via logs/metrics
4. **Remove when safe** (usage drops to acceptable level)

## Best Practices

### DO ✅
- Keep business logic in core services
- Use dependency injection
- Write comprehensive tests
- Document API changes
- Version breaking changes

### DON'T ❌
- Import between features
- Import from higher layers
- Mix version-specific logic in core
- Break v1 when adding v2
- Skip migration scripts

## Performance Considerations

### Database Queries
- Use async queries
- Implement pagination early
- Add indexes for common queries
- Use select loading for relationships

### Caching
```python
# Add caching in service layer
@lru_cache(maxsize=100)
async def get_product_by_id(self, product_id: int):
    ...
```

### Monitoring
- Log slow queries (>100ms)
- Track endpoint response times
- Monitor version usage distribution

## Security Checklist

- [ ] All endpoints require authentication (unless public)
- [ ] Input validation on all endpoints
- [ ] SQL injection protection (use ORM)
- [ ] Rate limiting implemented
- [ ] CORS properly configured
- [ ] Secrets in environment variables
- [ ] HTTPS in production

## Conclusion

This architecture provides:
- **Scalability**: Easy to add new features and versions
- **Maintainability**: Clear separation of concerns
- **Safety**: Old versions remain stable
- **Flexibility**: Gradual migration paths
- **Testability**: Isolated components are easy to test
