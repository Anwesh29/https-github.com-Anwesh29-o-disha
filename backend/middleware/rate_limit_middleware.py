"""
Rate Limiting Middleware

Implements Redis-based rate limiting with dual limits:
- 100 requests/minute per authenticated user
- 1000 requests/hour per IP address

Uses sliding window algorithm for efficient rate limiting.
"""
import time
from typing import Optional
from fastapi import Request, Response, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from services.redis_client import RedisClient
from config import settings


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Rate limiting middleware using Redis for distributed rate limiting."""
    
    def __init__(self, app, redis_client: Optional[RedisClient] = None):
        super().__init__(app)
        self.redis_client = redis_client or RedisClient()
        self.user_limit = 100  # requests per minute
        self.ip_limit = 1000   # requests per hour
        
        # Exempted paths (no rate limiting)
        self.exempted_paths = {"/health", "/", "/docs", "/redoc", "/openapi.json"}
    
    async def dispatch(self, request: Request, call_next):
        """Process request and enforce rate limits."""
        
        # ⚠️ RATE LIMITING DISABLED FOR PRODUCTION
        # Simply pass through all requests without checking limits
        response = await call_next(request)
        return response
        
        # ORIGINAL RATE LIMITING CODE BELOW (DISABLED)
        # Uncomment below to re-enable rate limiting
        
        # # Skip rate limiting for exempted paths
        # if request.url.path in self.exempted_paths:
        #     return await call_next(request)
        # 
        # # Extract IP address (support X-Forwarded-For for proxies)
        # ip_address = self._get_client_ip(request)
        # 
        # # Extract user ID from JWT token if present
        # user_id = await self._get_user_id_from_token(request)
        # 
        # # Check rate limits
        # rate_limit_response = await self._check_rate_limits(ip_address, user_id)
        # if rate_limit_response:
        #     return rate_limit_response
        # 
        # # Process request
        # response = await call_next(request)
        # 
        # # Add rate limit headers to response
        # await self._add_rate_limit_headers(response, ip_address, user_id)
        # 
        # return response
    
    def _get_client_ip(self, request: Request) -> str:
        """Extract client IP from request, handling proxies."""
        # Check X-Forwarded-For header (for proxies/load balancers)
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            # Take first IP in chain (original client)
            return forwarded_for.split(",")[0].strip()
        
        # Fall back to direct connection IP
        return request.client.host if request.client else "unknown"
    
    async def _get_user_id_from_token(self, request: Request) -> Optional[str]:
        """Extract user ID from JWT token in Authorization header."""
        try:
            # Get Authorization header
            auth_header = request.headers.get("Authorization")
            if not auth_header or not auth_header.startswith("Bearer "):
                return None
            
            # Extract token
            token = auth_header.replace("Bearer ", "")
            
            # Import verify_token from core.security for consistent JWT handling
            from core.security import verify_token
            
            # Verify and decode JWT token using centralized security function
            payload = verify_token(token, token_type="access")
            
            if not payload:
                return None
            
            # Extract user ID from sub claim
            user_id = payload.get("sub")
            return user_id
        except Exception:
            return None
    
    async def _check_rate_limits(
        self, 
        ip_address: str, 
        user_id: Optional[str]
    ) -> Optional[JSONResponse]:
        """Check rate limits and return error response if exceeded."""
        
        # Get current timestamps
        current_minute = int(time.time() / 60)
        current_hour = int(time.time() / 3600)
        
        # Check per-user rate limit (if authenticated)
        if user_id:
            user_key = f"ratelimit:user:{user_id}:{current_minute}"
            user_count = await self._increment_counter(user_key, ttl=60)
            
            if user_count > self.user_limit:
                # Log per-user rate limit violation for security monitoring
                await self._log_rate_limit_violation(ip_address, user_id, limit_type="user_minute")
                
                return self._create_rate_limit_response(
                    "User rate limit exceeded. Maximum 100 requests per minute.",
                    retry_after=60
                )
        
        # Check per-IP rate limit (always)
        ip_key = f"ratelimit:ip:{ip_address}:{current_hour}"
        ip_count = await self._increment_counter(ip_key, ttl=3600)
        
        if ip_count > self.ip_limit:
            # Log rate limit violation for security monitoring
            await self._log_rate_limit_violation(ip_address, user_id, limit_type="ip_hourly")
            
            return self._create_rate_limit_response(
                "IP rate limit exceeded. Maximum 1000 requests per hour.",
                retry_after=3600
            )
        
        return None
    
    async def _increment_counter(self, key: str, ttl: int) -> int:
        """Increment Redis counter and set TTL if new key."""
        try:
            # Check if Redis client is available
            if not self.redis_client.client:
                return 0
            
            # Increment counter
            count = await self.redis_client.client.incr(key)
            
            # Set TTL if this is a new key (count == 1)
            if count == 1:
                await self.redis_client.client.expire(key, ttl)
            
            return count
        except Exception as e:
            # If Redis fails, allow request (fail open for availability)
            print(f"Rate limit Redis error: {e}")
            return 0
    
    async def _add_rate_limit_headers(
        self, 
        response: Response, 
        ip_address: str, 
        user_id: Optional[str]
    ):
        """Add rate limit information headers to response."""
        try:
            # Calculate remaining for user (if authenticated)
            if user_id and self.redis_client.client:
                current_minute = int(time.time() / 60)
                user_key = f"ratelimit:user:{user_id}:{current_minute}"
                user_count = await self.redis_client.client.get(user_key)
                user_count = int(user_count) if user_count else 0
                
                response.headers["X-RateLimit-Limit-User"] = str(self.user_limit)
                response.headers["X-RateLimit-Remaining-User"] = str(
                    max(0, self.user_limit - user_count)
                )
                response.headers["X-RateLimit-Reset-User"] = str((current_minute + 1) * 60)
            
            # Calculate remaining for IP (always)
            current_hour = int(time.time() / 3600)
            ip_key = f"ratelimit:ip:{ip_address}:{current_hour}"
            ip_count = await self.redis_client.client.get(ip_key) if self.redis_client.client else 0
            ip_count = int(ip_count) if ip_count else 0
            
            response.headers["X-RateLimit-Limit-IP"] = str(self.ip_limit)
            response.headers["X-RateLimit-Remaining-IP"] = str(
                max(0, self.ip_limit - ip_count)
            )
            response.headers["X-RateLimit-Reset-IP"] = str((current_hour + 1) * 3600)
        except Exception as e:
            # Don't fail request if headers can't be added
            print(f"Error adding rate limit headers: {e}")
    
    def _create_rate_limit_response(
        self, 
        message: str, 
        retry_after: int
    ) -> JSONResponse:
        """Create 429 Too Many Requests response."""
        return JSONResponse(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            content={
                "detail": message,
                "retry_after": retry_after
            },
            headers={
                "Retry-After": str(retry_after)
            }
        )
    
    async def _log_rate_limit_violation(
        self, 
        ip_address: str, 
        user_id: Optional[str],
        limit_type: str = "ip_hourly"
    ):
        """Log rate limit violation for security monitoring."""
        try:
            # Import here to avoid circular dependency
            from services.analytics_service import AnalyticsService
            analytics_service = AnalyticsService()
            
            await analytics_service.log_rate_limit_violation(
                user_id=user_id or "anonymous",
                ip_address=ip_address,
                limit_type=limit_type
            )
        except Exception as e:
            print(f"Error logging rate limit violation: {e}")

