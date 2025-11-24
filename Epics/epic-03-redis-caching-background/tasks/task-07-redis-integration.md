# Task 07: Redis Integration

**Epic:** Redis, Caching & Background Tasks
**Timeline:** Days 15-16
**Estimated Effort:** 16 hours

## Description
Set up Redis connection, implement caching utilities with decorators, add caching to frequently accessed endpoints, and create cache warming strategies for optimal performance.

## Acceptance Criteria

### Day 15: Redis Setup & Caching Utilities
- [ ] Set up Redis connection in `shared/database/redis.py`:
  - [ ] Async Redis client configuration
  - [ ] Connection pooling setup
  - [ ] Health check functionality
  - [ ] Environment-based configuration
- [ ] Implement caching utilities in `shared/utils/cache.py`:
  - [ ] Cache decorator for functions
  - [ ] Cache key generation utilities
  - [ ] Cache invalidation helpers
  - [ ] TTL (Time To Live) management
  - [ ] Serialization/deserialization for complex objects
- [ ] Create cache configuration management:
  - [ ] Different TTL values for different data types
  - [ ] Cache namespace management
  - [ ] Environment-specific cache settings

### Day 16: Endpoint Caching & Cache Warming
- [ ] Add caching to frequently accessed endpoints:
  - [ ] Cache user sessions (30 min TTL)
  - [ ] Cache project lists (5 min TTL)
  - [ ] Cache task counts/statistics (2 min TTL)
  - [ ] Cache user profile data (15 min TTL)
- [ ] Implement cache warming strategy:
  - [ ] Warm cache on application startup
  - [ ] Background cache refresh for critical data
  - [ ] Cache preloading for common queries
- [ ] Add cache invalidation triggers:
  - [ ] Invalidate on data updates
  - [ ] Pattern-based cache clearing
  - [ ] Selective cache invalidation

## Technical Requirements

### Redis Configuration
```python
# shared/database/redis.py
import redis.asyncio as redis
from typing import Optional, Any
import json
import pickle

class RedisClient:
    def __init__(self):
        self.redis: Optional[redis.Redis] = None

    async def connect(self):
        self.redis = redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=False,
            max_connections=20
        )

    async def disconnect(self):
        if self.redis:
            await self.redis.close()

    async def get(self, key: str) -> Optional[Any]:
        if not self.redis:
            return None

        data = await self.redis.get(key)
        if data:
            return pickle.loads(data)
        return None

    async def set(
        self,
        key: str,
        value: Any,
        ttl: int = 300
    ) -> bool:
        if not self.redis:
            return False

        serialized = pickle.dumps(value)
        return await self.redis.setex(key, ttl, serialized)
```

### Cache Decorator
```python
# shared/utils/cache.py
from functools import wraps
from typing import Callable, Any, Optional
import hashlib
import json

def cache(
    ttl: int = 300,
    key_prefix: str = "",
    invalidate_on: Optional[list] = None
):
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Generate cache key
            cache_key = generate_cache_key(
                func.__name__,
                args,
                kwargs,
                key_prefix
            )

            # Try to get from cache
            cached_result = await redis_client.get(cache_key)
            if cached_result is not None:
                return cached_result

            # Execute function and cache result
            result = await func(*args, **kwargs)
            await redis_client.set(cache_key, result, ttl)

            return result
        return wrapper
    return decorator

def generate_cache_key(
    func_name: str,
    args: tuple,
    kwargs: dict,
    prefix: str = ""
) -> str:
    # Create deterministic cache key
    key_data = {
        "function": func_name,
        "args": str(args),
        "kwargs": sorted(kwargs.items())
    }
    key_string = json.dumps(key_data, sort_keys=True)
    key_hash = hashlib.md5(key_string.encode()).hexdigest()

    return f"{prefix}:{func_name}:{key_hash}"
```

### Cached Endpoints Implementation
```python
# Example: Cached user sessions
@cache(ttl=1800, key_prefix="user_session")
async def get_user_session(user_id: str) -> Optional[dict]:
    # Fetch user session data
    pass

# Example: Cached project lists
@cache(ttl=300, key_prefix="project_list")
async def get_user_projects(user_id: str, filters: dict) -> list:
    # Fetch user's projects
    pass

# Example: Cached task statistics
@cache(ttl=120, key_prefix="task_stats")
async def get_task_statistics(user_id: str) -> dict:
    # Calculate task statistics
    pass
```

### Cache Invalidation Strategy
```python
class CacheInvalidator:
    @staticmethod
    async def invalidate_user_cache(user_id: str):
        patterns = [
            f"user_session:*:{user_id}*",
            f"project_list:*:{user_id}*",
            f"task_stats:*:{user_id}*"
        ]
        await invalidate_cache_patterns(patterns)

    @staticmethod
    async def invalidate_project_cache(project_id: str):
        patterns = [
            f"project_list:*:{project_id}*",
            f"task_stats:*:{project_id}*"
        ]
        await invalidate_cache_patterns(patterns)

async def invalidate_cache_patterns(patterns: list[str]):
    for pattern in patterns:
        keys = await redis_client.redis.keys(pattern)
        if keys:
            await redis_client.redis.delete(*keys)
```

### Cache Warming Implementation
```python
class CacheWarmer:
    async def warm_startup_cache(self):
        """Warm cache on application startup"""
        # Warm frequently accessed data
        await self.warm_user_statistics()
        await self.warm_project_summaries()

    async def warm_user_statistics(self):
        """Pre-calculate user statistics"""
        active_users = await get_active_users()
        for user in active_users:
            await get_task_statistics(user.id)

    async def warm_project_summaries(self):
        """Pre-calculate project summaries"""
        active_projects = await get_active_projects()
        for project in active_projects:
            await get_project_summary(project.id)
```

## Definition of Done
- [ ] Redis connection established and working
- [ ] Cache utilities and decorators implemented
- [ ] Caching added to frequently accessed endpoints
- [ ] Cache invalidation system working
- [ ] Cache warming strategy implemented
- [ ] Redis health checks functional
- [ ] Cache hit/miss metrics available
- [ ] Unit tests for caching utilities
- [ ] Integration tests for cached endpoints

## Files to Create
- `shared/database/redis.py`
- `shared/utils/cache.py`
- `shared/services/cache_service.py`
- `shared/utils/cache_warming.py`
- `shared/middleware/cache_middleware.py`

## Testing
- [ ] Test Redis connection and disconnection
- [ ] Test cache decorator functionality
- [ ] Test cache key generation
- [ ] Test cache invalidation
- [ ] Test cache warming on startup
- [ ] Test TTL expiration
- [ ] Test cache hit/miss scenarios
- [ ] Test error handling when Redis is unavailable

## Performance Metrics
- [ ] Cache hit ratio monitoring
- [ ] Response time improvements
- [ ] Memory usage optimization
- [ ] Redis connection pool efficiency

## Cache Strategy by Endpoint

### High-Frequency, Low-Change Data (Long TTL)
- User profile data: 15 minutes
- Project metadata: 10 minutes
- User permissions: 20 minutes

### Medium-Frequency, Medium-Change Data (Medium TTL)
- Project lists: 5 minutes
- Task counts: 2 minutes
- User statistics: 5 minutes

### High-Frequency, High-Change Data (Short TTL)
- User sessions: 30 minutes
- Recent activity: 1 minute
- Real-time notifications: 30 seconds

## Error Handling
- [ ] Graceful degradation when Redis is unavailable
- [ ] Fallback to database when cache misses
- [ ] Retry logic for Redis connection failures
- [ ] Monitoring and alerting for cache issues

## Security Considerations
- [ ] Secure Redis connection (AUTH, TLS)
- [ ] Cache key namespacing to prevent collisions
- [ ] Sensitive data handling in cache
- [ ] Cache access control and isolation
