"""
Security utilities for password hashing and JWT token management.
"""

import hashlib
import secrets
from datetime import datetime, timedelta
from uuid import uuid4
from typing import List, Tuple

from passlib.context import CryptContext
from jose import jwt, JWTError
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings

# Password hashing context using bcrypt with explicit rounds (industry standard: 12)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=12)


def hash_password(password: str) -> str:
    """
    Hash a plain password using bcrypt.

    Args:
        password: Plain text password

    Returns:
        Hashed password string
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain password against a hashed password.

    Args:
        plain_password: Plain text password to verify
        hashed_password: Hashed password to compare against

    Returns:
        True if password matches, False otherwise
    """
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """
    Create a JWT access token.

    Args:
        data: Dictionary of claims to encode in the token
        expires_delta: Optional expiration time delta

    Returns:
        Encoded JWT token string
    """
    to_encode = data.copy()

    # Calculate expiration time
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)

    # Add standard claims
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "access"
    })

    # Encode token
    encoded_jwt = jwt.encode(
        to_encode,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )

    return encoded_jwt


def create_refresh_token() -> tuple[str, str, str]:
    """
    Create a refresh token with JTI and hash for database storage.

    Returns:
        Tuple of (token, jti, token_hash)
    """
    # Generate random token
    token = secrets.token_urlsafe(64)

    # Generate unique JWT ID
    jti = str(uuid4())

    # Hash token for database storage
    token_hash = hashlib.sha256(token.encode()).hexdigest()

    return token, jti, token_hash


def verify_token(token: str, token_type: str = "access") -> dict | None:
    """
    Verify and decode a JWT token.

    Args:
        token: JWT token string to verify
        token_type: Expected token type ('access' or 'refresh')

    Returns:
        Decoded token payload if valid, None otherwise
    """
    try:
        # Decode token
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )

        # Debug: Log token contents
        print(f"[SECURITY] Token decoded - user_id: {payload.get('sub')}, user_type: {payload.get('user_type')}, type: {payload.get('type')}")

        # Verify token type
        if payload.get("type") != token_type:
            print(f"[SECURITY] Token type mismatch - expected: {token_type}, got: {payload.get('type')}")
            return None

        return payload

    except JWTError as e:
        print(f"[SECURITY] JWT decode error: {str(e)}")
        return None


def hash_refresh_token(token: str) -> str:
    """
    Hash a refresh token for database lookup.

    Args:
        token: Refresh token string

    Returns:
        SHA256 hash of the token
    """
    return hashlib.sha256(token.encode()).hexdigest()


# ============================================================================
# PASSWORD HISTORY FUNCTIONS (Security & Compliance)
# ============================================================================


async def check_password_history(
    user_id: str, 
    user_type: str,
    new_password: str, 
    db: AsyncSession,
    history_count: int = 3
) -> Tuple[bool, str]:
    """
    Check if new password was used before (prevent password reuse).
    
    Args:
        user_id: User ID
        user_type: Type of user ('student', 'employer', 'university_admin')
        new_password: Plain text password to check
        db: Database session
        history_count: Number of previous passwords to check (default: 3)
    
    Returns:
        Tuple of (is_reused: bool, message: str)
        - (True, "Password was used before") if password was previously used
        - (False, "") if password is unique
    """
    try:
        # Import here to avoid circular dependency
        from backend.models.password_history import PasswordHistory
        
        # Query last N password hashes for this user
        stmt = (
            select(PasswordHistory)
            .where(PasswordHistory.user_id == user_id)
            .where(PasswordHistory.user_type == user_type)
            .order_by(PasswordHistory.created_at.desc())
            .limit(history_count)
        )
        
        result = await db.execute(stmt)
        password_history = result.scalars().all()
        
        # Check new password against each historical hash
        for historical_password in password_history:
            if verify_password(new_password, historical_password.password_hash):
                return True, f"Password was used in the last {history_count} password changes. Please choose a different password."
        
        # Password is unique
        return False, ""
    
    except Exception as e:
        # If password history check fails, log error but don't block password change
        # (fail open for availability, but log the issue)
        print(f"Error checking password history: {e}")
        return False, ""


async def store_password_history(
    user_id: str,
    user_type: str,
    password_hash: str,
    db: AsyncSession,
    keep_count: int = 3
) -> bool:
    """
    Store password hash in history and clean up old records.
    
    Args:
        user_id: User ID
        user_type: Type of user
        password_hash: Bcrypt hashed password
        db: Database session
        keep_count: Number of password history records to keep (default: 3)
    
    Returns:
        True if stored successfully
    """
    try:
        # Import here to avoid circular dependency
        from backend.models.password_history import PasswordHistory
        
        # Create new password history record
        new_history = PasswordHistory(
            id=str(uuid4()),
            user_id=user_id,
            user_type=user_type,
            password_hash=password_hash,
            created_at=datetime.utcnow()
        )
        
        db.add(new_history)
        await db.commit()
        
        # Clean up old password history records (keep only last N)
        # Query all history records for this user
        stmt = (
            select(PasswordHistory)
            .where(PasswordHistory.user_id == user_id)
            .where(PasswordHistory.user_type == user_type)
            .order_by(PasswordHistory.created_at.desc())
        )
        
        result = await db.execute(stmt)
        all_history = result.scalars().all()
        
        # If more than keep_count records, delete oldest ones
        if len(all_history) > keep_count:
            records_to_delete = all_history[keep_count:]
            for record in records_to_delete:
                await db.delete(record)
            
            await db.commit()
        
        return True
    
    except Exception as e:
        # If password history storage fails, log error but don't block operation
        print(f"Error storing password history: {e}")
        await db.rollback()
        return False


async def cleanup_old_password_history(
    db: AsyncSession,
    older_than_days: int = 365
) -> int:
    """
    Clean up password history records older than specified days.
    
    This can be run as a scheduled task (e.g., monthly) to remove very old records.
    
    Args:
        db: Database session
        older_than_days: Delete records older than this many days (default: 365)
    
    Returns:
        Number of records deleted
    """
    try:
        # Import here to avoid circular dependency
        from backend.models.password_history import PasswordHistory
        
        # Calculate cutoff date
        cutoff_date = datetime.utcnow() - timedelta(days=older_than_days)
        
        # Delete old records
        stmt = (
            delete(PasswordHistory)
            .where(PasswordHistory.created_at < cutoff_date)
        )
        
        result = await db.execute(stmt)
        deleted_count = result.rowcount
        
        await db.commit()
        
        return deleted_count
    
    except Exception as e:
        print(f"Error cleaning up password history: {e}")
        await db.rollback()
        return 0

