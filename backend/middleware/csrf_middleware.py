"""
CSRF Protection Middleware

Implements token-based CSRF protection for state-changing operations.
Protects POST, PUT, DELETE requests from Cross-Site Request Forgery attacks.
"""
import secrets
from typing import Optional, Set
from fastapi import Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from services.redis_client import RedisClient
from config import settings


class CSRFProtectionMiddleware(BaseHTTPMiddleware):
    """CSRF protection middleware using Redis for token storage."""
    
    # HTTP methods that require CSRF protection
    PROTECTED_METHODS: Set[str] = {"POST", "PUT", "DELETE", "PATCH"}
    
    # Paths exempted from CSRF protection (public endpoints)
    EXEMPTED_PATHS: Set[str] = {
        "/api/auth/login",
        "/api/auth/register/student",
        "/api/auth/register/employer",
        "/api/auth/register/university-admin",
        "/api/auth/refresh",
        "/health",
        "/docs",
        "/redoc",
        "/openapi.json"
    }
    
    def __init__(self, app, redis_client: Optional[RedisClient] = None):
        super().__init__(app)
        self.redis_client = redis_client or RedisClient()
        self.token_ttl = 86400  # 24 hours
    
    async def dispatch(self, request: Request, call_next):
        """Process request and validate CSRF token if required."""
        
        # Skip CSRF protection for safe methods (GET, HEAD, OPTIONS)
        if request.method not in self.PROTECTED_METHODS:
            return await call_next(request)
        
        # Skip CSRF protection for exempted paths
        if request.url.path in self.EXEMPTED_PATHS:
            return await call_next(request)
        
        # Validate CSRF token
        is_valid = await self._validate_csrf_token(request)
        if not is_valid:
            return JSONResponse(
                status_code=status.HTTP_403_FORBIDDEN,
                content={
                    "detail": "CSRF token validation failed. Please refresh and try again."
                }
            )
        
        # Process request
        response = await call_next(request)
        return response
    
    async def _validate_csrf_token(self, request: Request) -> bool:
        """Validate CSRF token from request header against stored token."""
        try:
            # Extract user ID from JWT token
            user_id = await self._get_user_id_from_token(request)
            if not user_id:
                # No user ID means not authenticated - skip CSRF for public endpoints
                return True
            
            # Get CSRF token from request header
            csrf_token = request.headers.get("X-CSRF-Token")
            if not csrf_token:
                return False
            
            # Validate token against Redis
            redis_key = f"csrf:{user_id}:{csrf_token}"
            stored_token = await self.redis_client.get(redis_key)
            
            # Check if token exists and matches
            if stored_token:
                return True
            
            return False
        except Exception as e:
            print(f"CSRF validation error: {e}")
            return False
    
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
    
    @staticmethod
    def generate_csrf_token() -> str:
        """Generate a new CSRF token."""
        return secrets.token_urlsafe(32)
    
    async def store_csrf_token(self, user_id: str, csrf_token: str):
        """Store CSRF token in Redis with TTL."""
        try:
            redis_key = f"csrf:{user_id}:{csrf_token}"
            await self.redis_client.setex(redis_key, self.token_ttl, "valid")
        except Exception as e:
            print(f"Error storing CSRF token: {e}")
    
    async def invalidate_csrf_token(self, user_id: str, csrf_token: str):
        """Invalidate a specific CSRF token (on logout)."""
        try:
            redis_key = f"csrf:{user_id}:{csrf_token}"
            await self.redis_client.delete(redis_key)
        except Exception as e:
            print(f"Error invalidating CSRF token: {e}")
    
    async def invalidate_all_csrf_tokens(self, user_id: str):
        """Invalidate all CSRF tokens for a user (on logout/password change)."""
        try:
            # Delete all CSRF tokens for this user using pattern matching
            pattern = f"csrf:{user_id}:*"
            await self.redis_client.delete_pattern(pattern)
        except Exception as e:
            print(f"Error invalidating all CSRF tokens: {e}")

