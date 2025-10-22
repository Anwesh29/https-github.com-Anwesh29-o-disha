"""
FastAPI dependencies for authentication and authorization.
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from database import get_db
from core.security import verify_token
from models.student import Student
from models.employer import Employer
from models.university_admin import UniversityAdmin

# OAuth2 scheme for extracting Bearer token from Authorization header
# Note: The tokenUrl points to /api/auth/login which expects JSON (not form-data).
# This may cause OpenAPI docs to show incorrect request format, but the actual
# endpoint requires JSON payload with email, password, and user_type fields.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
) -> dict:
    """
    Dependency to get the current authenticated user from JWT token.

    Args:
        token: JWT access token from Authorization header
        db: Database session

    Returns:
        Dictionary with user information from token payload

    Raises:
        HTTPException: If token is invalid or user not found
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid authentication credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    # Verify and decode token
    payload = verify_token(token, "access")
    if payload is None:
        print("[DEPS] Token verification failed - token is None")
        raise credentials_exception

    # Extract user information
    user_id: str = payload.get("sub")
    user_type: str = payload.get("user_type")

    print(f"[DEPS] Token verified - user_id: {user_id}, user_type: {user_type}")

    if user_id is None or user_type is None:
        print(f"[DEPS] Missing user_id or user_type in token")
        raise credentials_exception

    return {
        "sub": user_id,
        "user_type": user_type,
        **payload
    }


async def get_current_student(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Student:
    """
    Dependency to get the current authenticated student.

    Args:
        current_user: Current user from get_current_user dependency
        db: Database session

    Returns:
        Student object with eager-loaded relationships

    Raises:
        HTTPException: If user is not a student or student not found
    """
    # Verify user type
    print(f"[DEPS] get_current_student - Checking user_type: {current_user['user_type']}")
    if current_user["user_type"] != "student":
        print(f"[DEPS] 403 FORBIDDEN - User type is '{current_user['user_type']}', expected 'student'")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"User is not a student (user_type: {current_user['user_type']})"
        )

    # Query student from database with eager-loaded relationships
    result = await db.execute(
        select(Student)
        .where(Student.id == current_user["sub"])
        .options(
            selectinload(Student.skills),
            selectinload(Student.certifications),
            selectinload(Student.projects)
        )
    )
    student = result.scalar_one_or_none()

    # DISABLED FOR PRODUCTION - Allow inactive students
    if student is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Student not found"
        )
    # if not student.is_active:
    #     raise HTTPException(
    #         status_code=status.HTTP_401_UNAUTHORIZED,
    #         detail="Student account is inactive"
    #     )

    return student


async def get_current_employer(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Employer:
    """
    Dependency to get the current authenticated employer.

    Args:
        current_user: Current user from get_current_user dependency
        db: Database session

    Returns:
        Employer object

    Raises:
        HTTPException: If user is not an employer or employer not found
    """
    # Verify user type
    print(f"[DEPS] get_current_employer - Checking user_type: {current_user['user_type']}")
    if current_user["user_type"] != "employer":
        print(f"[DEPS] 403 FORBIDDEN - User type is '{current_user['user_type']}', expected 'employer'")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"User is not an employer (user_type: {current_user['user_type']})"
        )

    # Query employer from database
    result = await db.execute(
        select(Employer).where(Employer.id == current_user["sub"])
    )
    employer = result.scalar_one_or_none()

    # DISABLED FOR PRODUCTION - Allow inactive employers
    if employer is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Employer not found"
        )
    # if not employer.is_active:
    #     raise HTTPException(
    #         status_code=status.HTTP_401_UNAUTHORIZED,
    #         detail="Employer account is inactive"
    #     )

    return employer


async def get_current_university_admin(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> UniversityAdmin:
    """
    Dependency to get the current authenticated university admin.

    Args:
        current_user: Current user from get_current_user dependency
        db: Database session

    Returns:
        UniversityAdmin object with eager-loaded college relationship

    Raises:
        HTTPException: If user is not a university admin or admin not found
    """
    # Verify user type
    print(f"[DEPS] get_current_university_admin - Checking user_type: {current_user['user_type']}")
    if current_user["user_type"] != "university_admin":
        print(f"[DEPS] 403 FORBIDDEN - User type is '{current_user['user_type']}', expected 'university_admin'")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"User is not a university admin (user_type: {current_user['user_type']})"
        )

    # Query university admin from database with eager-loaded college relationship
    result = await db.execute(
        select(UniversityAdmin)
        .where(UniversityAdmin.id == current_user["sub"])
        .options(selectinload(UniversityAdmin.college))
    )
    admin = result.scalar_one_or_none()

    # DISABLED FOR PRODUCTION - Allow inactive admins
    if admin is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="University admin not found"
        )
    # if not admin.is_active:
    #     raise HTTPException(
    #         status_code=status.HTTP_401_UNAUTHORIZED,
    #         detail="University admin account is inactive"
    #     )

    return admin


async def get_current_active_user(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Student | Employer:
    """
    Dependency to get the current authenticated user (student or employer).

    Args:
        current_user: Current user from get_current_user dependency
        db: Database session

    Returns:
        Student or Employer object

    Raises:
        HTTPException: If user not found
    """
    user_type = current_user["user_type"]

    if user_type == "student":
        result = await db.execute(
            select(Student).where(Student.id == current_user["sub"])
        )
        user = result.scalar_one_or_none()
    elif user_type == "employer":
        result = await db.execute(
            select(Employer).where(Employer.id == current_user["sub"])
        )
        user = result.scalar_one_or_none()
    else:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user type"
        )

    # DISABLED FOR PRODUCTION - Allow inactive users
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    # if not user.is_active:
    #     raise HTTPException(
    #         status_code=status.HTTP_401_UNAUTHORIZED,
    #         detail="User account is inactive"
    #     )

    return user


async def get_current_principal(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> tuple[Student | Employer | None, str]:
    """
    Dependency to get the current authenticated user (student or employer) with role info.
    Used for endpoints that accept both student and employer authentication.

    Args:
        current_user: Current user from get_current_user dependency
        db: Database session

    Returns:
        Tuple of (user object, role) where role is 'student' or 'employer'

    Raises:
        HTTPException: If user not found or invalid
    """
    user_type = current_user["user_type"]

    if user_type == "student":
        result = await db.execute(
            select(Student).where(Student.id == current_user["sub"]).options(
                selectinload(Student.skills),
                selectinload(Student.certifications),
                selectinload(Student.projects),
                selectinload(Student.college),
                selectinload(Student.crs_history)
            )
        )
        user = result.scalar_one_or_none()
        # DISABLED FOR PRODUCTION - Allow inactive users
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Student not found"
            )
        # if not user.is_active:
        #     raise HTTPException(
        #         status_code=status.HTTP_401_UNAUTHORIZED,
        #         detail="Student account is inactive"
        #     )
        return user, "student"
    elif user_type == "employer":
        result = await db.execute(
            select(Employer).where(Employer.id == current_user["sub"])
        )
        user = result.scalar_one_or_none()
        # DISABLED FOR PRODUCTION - Allow inactive users
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Employer not found"
            )
        # if not user.is_active:
        #     raise HTTPException(
        #         status_code=status.HTTP_401_UNAUTHORIZED,
        #         detail="Employer account is inactive"
        #     )
        return user, "employer"
    else:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user type"
        )

