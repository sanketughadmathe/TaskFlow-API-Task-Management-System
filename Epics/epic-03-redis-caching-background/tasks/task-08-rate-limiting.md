# Task 08: Rate Limiting

**Epic:** Redis, Caching & Background Tasks
**Timeline:** Days 17-18
**Estimated Effort:** 16 hours

## Description
Implement Redis-based rate limiting middleware to protect API endpoints from abuse, with different limits for authenticated/anonymous users and various endpoint types.

## Acceptance Criteria

### Day 17: Rate Limiting Middleware
- [ ] Create `shared/middleware/rate_limiter.py`:
  - [ ] Redis-based rate limiting implementation
  - [ ] Sliding window rate limiting algorithm
  - [ ] Per-user and per-IP rate limits
  - [ ] Configurable rate limits per endpoint
  - [ ] Rate limit headers in responses
- [ ] Implement rate limiting strategies:
  - [ ] Token bucket algorithm for burst handling
  - [ ] Sliding window for smooth rate limiting
  - [ ] Different limits for different user roles
  - [ ] Whitelist/blacklist functionality
- [ ] Create rate limit configuration system:
  - [ ] Environment-based rate limit settings
  - [ ] Per-endpoint rate limit configuration
  - [ ] Dynamic rate limit adjustment

### Day 18: Endpoint Integration & Admin Features
- [ ] Apply rate limiting to endpoints:
  - [ ] Auth endpoints: 5 requests/minute
  - [ ] Read endpoints: 100 requests/minute
  - [ ] Write endpoints: 30 requests/minute
  - [ ] Admin endpoints: 200 requests/minute
- [ ] Add rate limit headers to responses:
  - [ ] `X-RateLimit-Limit`: Maximum requests allowed
  - [ ] `X-RateLimit-Remaining`: Remaining requests
  - [ ] `X-RateLimit-Reset`: Time when limit resets
  - [ ] `Retry-After`: Seconds to wait when limited
- [ ] Create admin endpoints for rate limit management:
  - [ ] View current rate limits for users
  - [ ] Reset rate limits for specific users
  - [ ] Adjust rate limits dynamically
  - [ ] Rate limit analytics and monitoring

## Technical Requirements

### Rate Limiting Middleware
```python
# shared/middleware/rate_limiter.py
import time
from typing import Optional, Dict, Any
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware

class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, redis_client):
        super().__init__(app)
        self.redis = redis_client
        self.rate_limits = self._load_rate_limits()

    async def dispatch(self, request: Request, call_next):
        # Get rate limit configuration for endpoint
        rate_limit = self._get_rate_limit(request)
        if not rate_limit:
            return await call_next(request)

        # Get identifier (user_id or IP)
        identifier = await self._get_identifier(request)

        # Check rate limit
        allowed, remaining, reset_time = await self._check_rate_limit(
            identifier, rate_limit
        )

        if not allowed:
            raise HTTPException(
                status_code=429,
                detail="Rate limit exceeded",
                headers={
                    "X-RateLimit-Limit": str(rate_limit["limit"]),
                    "X-RateLimit-Remaining": "0",
                    "X-RateLimit-Reset": str(reset_time),
                    "Retry-After": str(int(reset_time - time.time()))
                }
            )

        response = await call_next(request)

        # Add rate limit headers
        response.headers["X-RateLimit-Limit"] = str(rate_limit["limit"])
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        response.headers["X-RateLimit-Reset"] = str(reset_time)

        return response
```

### Sliding Window Rate Limiter
```python
class SlidingWindowRateLimiter:
    def __init__(self, redis_client):
        self.redis = redis_client

    async def is_allowed(
        self,
        key: str,
        limit: int,
        window: int
    ) -> tuple[bool, int, int]:
        """
        Check if request is allowed using sliding window
        Returns: (allowed, remaining, reset_time)
        """
        now = time.time()
        window_start = now - window

        # Use Redis pipeline for atomic operations
        pipe = self.redis.pipeline()

        # Remove expired entries
        pipe.zremrangebyscore(key, 0, window_start)

        # Count current requests
        pipe.zcard(key)

        # Add current request
        pipe.zadd(key, {str(now): now})

        # Set expiration
        pipe.expire(key, window)

        results = await pipe.execute()
        current_requests = results[1]

        allowed = current_requests < limit
        remaining = max(0, limit - current_requests - 1)
        reset_time = int(now + window)

        if not allowed:
            # Remove the request we just added
            await self.redis.zrem(key, str(now))

        return allowed, remaining, reset_time
```

### Rate Limit Configuration
```python
# Rate limit configurations
RATE_LIMITS = {
    # Authentication endpoints
    "POST:/api/v1/auth/login": {
        "limit": 5,
        "window": 60,  # 1 minute
        "per": "ip"
    },
    "POST:/api/v1/auth/register": {
        "limit": 3,
        "window": 300,  # 5 minutes
        "per": "ip"
    },

    # Read endpoints
    "GET:/api/v1/tasks": {
        "authenticated": {"limit": 100, "window": 60},
        "anonymous": {"limit": 10, "window": 60}
    },
    "GET:/api/v1/projects": {
        "authenticated": {"limit": 100, "window": 60},
        "anonymous": {"limit": 5, "window": 60}
    },

    # Write endpoints
    "POST:/api/v1/tasks": {
        "authenticated": {"limit": 30, "window": 60},
        "anonymous": {"limit": 0, "window": 60}  # Not allowed
    },
    "PATCH:/api/v1/tasks/*": {
        "authenticated": {"limit": 30, "window": 60},
        "anonymous": {"limit": 0, "window": 60}
    },

    # Admin endpoints
    "GET:/api/v1/users": {
        "admin": {"limit": 200, "window": 60},
        "default": {"limit": 0, "window": 60}  # Not allowed
    }
}
```

### Rate Limit Key Generation
```python
def generate_rate_limit_key(
    identifier: str,
    endpoint: str,
    method: str
) -> str:
    """Generate Redis key for rate limiting"""
    return f"rate_limit:{method}:{endpoint}:{identifier}"

async def get_identifier(request: Request) -> str:
    """Get identifier for rate limiting (user_id or IP)"""
    # Try to get authenticated user
    user = getattr(request.state, "user", None)
    if user:
        return f"user:{user.id}"

    # Fall back to IP address
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        return f"ip:{forwarded_for.split(',')[0].strip()}"

    return f"ip:{request.client.host}"
```

### Admin Rate Limit Management
```python
# features/admin/v1/routers.py
@router.get("/rate-limits/{identifier}")
async def get_rate_limit_status(
    identifier: str,
    current_user: User = Depends(require_admin)
):
    """Get current rate limit status for user/IP"""
    status = await rate_limit_service.get_status(identifier)
    return status

@router.delete("/rate-limits/{identifier}")
async def reset_rate_limit(
    identifier: str,
    current_user: User = Depends(require_admin)
):
    """Reset rate limit for user/IP"""
    await rate_limit_service.reset(identifier)
    return {"message": "Rate limit reset successfully"}

@router.get("/rate-limits/analytics")
async def get_rate_limit_analytics(
    current_user: User = Depends(require_admin)
):
    """Get rate limiting analytics"""
    analytics = await rate_limit_service.get_analytics()
    return analytics
```

## Definition of Done
- [ ] Rate limiting middleware implemented and working
- [ ] Different rate limits applied to different endpoints
- [ ] Rate limit headers added to all responses
- [ ] Admin endpoints for rate limit management
- [ ] Rate limit analytics and monitoring
- [ ] Whitelist/blacklist functionality
- [ ] Unit tests for rate limiting logic
- [ ] Integration tests for rate-limited endpoints

## Files to Create
- `shared/middleware/rate_limiter.py`
- `shared/services/rate_limit_service.py`
- `shared/utils/rate_limit_config.py`
- `features/admin/v1/rate_limit_routers.py`

## Testing
- [ ] Test rate limiting with different limits
- [ ] Test rate limit headers in responses
- [ ] Test rate limit reset functionality
- [ ] Test different identifiers (user vs IP)
- [ ] Test rate limit bypass for whitelisted users
- [ ] Test rate limiting under high load
- [ ] Test error handling when Redis is unavailable

## Rate Limit Specifications

### Authentication Endpoints
- Login: 5 requests/minute per IP
- Register: 3 requests/5 minutes per IP
- Refresh token: 10 requests/minute per user

### Read Endpoints (Authenticated Users)
- List tasks: 100 requests/minute
- List projects: 100 requests/minute
- Get user profile: 50 requests/minute

### Read Endpoints (Anonymous Users)
- Health check: No limit
- API documentation: 20 requests/minute
- Other endpoints: 10 requests/minute

### Write Endpoints (Authenticated Users)
- Create task: 30 requests/minute
- Update task: 30 requests/minute
- Delete task: 20 requests/minute
- Create project: 10 requests/minute

### Admin Endpoints
- User management: 200 requests/minute
- System analytics: 100 requests/minute
- Rate limit management: 50 requests/minute

## Monitoring and Analytics
- [ ] Track rate limit violations
- [ ] Monitor rate limit effectiveness
- [ ] Alert on unusual rate limit patterns
- [ ] Dashboard for rate limit metrics

## Error Handling
- [ ] Graceful degradation when Redis is unavailable
- [ ] Proper error messages for rate limit exceeded
- [ ] Logging of rate limit violations
- [ ] Automatic recovery from Redis failures

## Security Considerations
- [ ] Prevent rate limit bypass attempts
- [ ] Secure rate limit key generation
- [ ] Protection against distributed attacks
- [ ] Rate limit for security-sensitive endpoints
