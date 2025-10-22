"""
Comprehensive tests for authentication endpoints.
"""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timedelta

from models.student import Student
from models.employer import Employer
from models.college import College
from models.refresh_token import RefreshToken
from core.security import verify_password, verify_token, hash_refresh_token


@pytest.mark.asyncio
async def test_register_student_success(client: AsyncClient, test_college: College):
    """Test successful student registration."""
    response = await client.post(
        "/api/auth/register/student",
        json={
            "email": "newstudent@example.com",
            "password": "SecurePass123!",
            "first_name": "New",
            "last_name": "Student",
            "college_id": test_college.id,
            "branch": "Computer Science",
            "year": 2,
            "phone": "+91-9999999999"
        }
    )

    assert response.status_code == 201
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["user_type"] == "student"
    assert data["token_type"] == "bearer"
    assert "user_id" in data

    # Verify token is valid
    token_payload = verify_token(data["access_token"], "access")
    assert token_payload is not None
    assert token_payload["user_type"] == "student"


@pytest.mark.asyncio
async def test_register_student_duplicate_email(
    client: AsyncClient, test_student: Student, test_college: College
):
    """Test student registration with duplicate email fails."""
    response = await client.post(
        "/api/auth/register/student",
        json={
            "email": test_student.email,
            "password": "SecurePass123!",
            "first_name": "Duplicate",
            "last_name": "Student",
            "college_id": test_college.id,
            "branch": "Computer Science",
            "year": 2
        }
    )

    assert response.status_code == 400
    assert "already registered" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_register_student_invalid_college(client: AsyncClient):
    """Test student registration with non-existent college fails."""
    response = await client.post(
        "/api/auth/register/student",
        json={
            "email": "newstudent@example.com",
            "password": "SecurePass123!",
            "first_name": "New",
            "last_name": "Student",
            "college_id": "invalid-college-id",
            "branch": "Computer Science",
            "year": 2
        }
    )

    assert response.status_code == 404
    assert "college not found" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_register_student_weak_password(client: AsyncClient, test_college: College):
    """Test student registration with weak password fails."""
    response = await client.post(
        "/api/auth/register/student",
        json={
            "email": "newstudent@example.com",
            "password": "weak",
            "first_name": "New",
            "last_name": "Student",
            "college_id": test_college.id,
            "branch": "Computer Science",
            "year": 2
        }
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_register_employer_success(client: AsyncClient):
    """Test successful employer registration."""
    response = await client.post(
        "/api/auth/register/employer",
        json={
            "email": "newemployer@techcorp.com",
            "password": "SecurePass123!",
            "company_name": "New Tech Corp",
            "industry": "IT",
            "company_size": "medium"
        }
    )

    assert response.status_code == 201
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["user_type"] == "employer"
    assert "user_id" in data


@pytest.mark.asyncio
async def test_register_employer_duplicate_email(
    client: AsyncClient, test_employer: Employer
):
    """Test employer registration with duplicate email fails."""
    response = await client.post(
        "/api/auth/register/employer",
        json={
            "email": test_employer.email,
            "password": "SecurePass123!",
            "company_name": "Duplicate Corp"
        }
    )

    assert response.status_code == 400
    assert "already registered" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_login_student_success(client: AsyncClient, test_student: Student):
    """Test successful student login."""
    response = await client.post(
        "/api/auth/login",
        json={
            "email": test_student.email,
            "password": "TestPass123!",
            "user_type": "student"
        }
    )

    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["user_type"] == "student"
    assert data["user_id"] == test_student.id


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient, test_student: Student):
    """Test login with incorrect password fails."""
    response = await client.post(
        "/api/auth/login",
        json={
            "email": test_student.email,
            "password": "WrongPassword123!",
            "user_type": "student"
        }
    )

    assert response.status_code == 401
    assert "incorrect" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_login_nonexistent_user(client: AsyncClient):
    """Test login with non-existent user fails."""
    response = await client.post(
        "/api/auth/login",
        json={
            "email": "nonexistent@example.com",
            "password": "TestPass123!",
            "user_type": "student"
        }
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_login_wrong_user_type(client: AsyncClient, test_student: Student):
    """Test login with wrong user type fails."""
    response = await client.post(
        "/api/auth/login",
        json={
            "email": test_student.email,
            "password": "TestPass123!",
            "user_type": "employer"
        }
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_refresh_token_success(
    client: AsyncClient, test_student: Student, db_session: AsyncSession
):
    """Test successful token refresh."""
    # Login to get initial tokens
    login_response = await client.post(
        "/api/auth/login",
        json={
            "email": test_student.email,
            "password": "TestPass123!",
            "user_type": "student"
        }
    )
    assert login_response.status_code == 200
    tokens = login_response.json()
    refresh_token = tokens["refresh_token"]
    original_access_token = tokens["access_token"]

    # Refresh token
    refresh_response = await client.post(
        "/api/auth/refresh",
        json={"refresh_token": refresh_token}
    )

    assert refresh_response.status_code == 200
    new_tokens = refresh_response.json()
    assert "access_token" in new_tokens
    assert "refresh_token" in new_tokens
    assert new_tokens["access_token"] != original_access_token
    assert new_tokens["refresh_token"] != refresh_token

    # Verify old refresh token is marked as used
    token_hash = hash_refresh_token(refresh_token)
    result = await db_session.execute(
        select(RefreshToken).where(RefreshToken.token_hash == token_hash)
    )
    old_token = result.scalar_one_or_none()
    assert old_token is not None
    assert old_token.used is True


@pytest.mark.asyncio
async def test_refresh_token_reuse_detection(
    client: AsyncClient, test_student: Student, db_session: AsyncSession
):
    """Test that token reuse is detected and token family is invalidated."""
    # Login to get initial tokens
    login_response = await client.post(
        "/api/auth/login",
        json={
            "email": test_student.email,
            "password": "TestPass123!",
            "user_type": "student"
        }
    )
    tokens = login_response.json()
    refresh_token = tokens["refresh_token"]

    # Use refresh token once (successfully)
    first_refresh = await client.post(
        "/api/auth/refresh",
        json={"refresh_token": refresh_token}
    )
    assert first_refresh.status_code == 200

    # Try to use same refresh token again (should fail)
    second_refresh = await client.post(
        "/api/auth/refresh",
        json={"refresh_token": refresh_token}
    )
    assert second_refresh.status_code == 401
    assert "reuse" in second_refresh.json()["detail"].lower()

    # Verify token family is invalidated
    token_hash = hash_refresh_token(refresh_token)
    result = await db_session.execute(
        select(RefreshToken).where(RefreshToken.token_hash == token_hash)
    )
    token = result.scalar_one_or_none()
    assert token.family_invalidated is True


@pytest.mark.asyncio
async def test_refresh_token_invalid(client: AsyncClient):
    """Test refresh with invalid token fails."""
    response = await client.post(
        "/api/auth/refresh",
        json={"refresh_token": "invalid_token_string"}
    )

    assert response.status_code == 401
    assert "invalid" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_get_current_user_authenticated(
    client: AsyncClient, test_student: Student, student_token: str
):
    """Test getting current user info with valid token."""
    response = await client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {student_token}"}
    )

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == test_student.id
    assert data["email"] == test_student.email
    assert data["first_name"] == test_student.first_name


@pytest.mark.asyncio
async def test_get_current_user_no_token(client: AsyncClient):
    """Test getting current user without token fails."""
    response = await client.get("/api/auth/me")

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_current_user_invalid_token(client: AsyncClient):
    """Test getting current user with invalid token fails."""
    response = await client.get(
        "/api/auth/me",
        headers={"Authorization": "Bearer invalid_token"}
    )

    assert response.status_code == 401


def test_password_hashing():
    """Test password hashing and verification."""
    from core.security import hash_password, verify_password

    plain_password = "TestPassword123!"
    hashed = hash_password(plain_password)

    # Hash should be different from plain text
    assert hashed != plain_password

    # Verification should work
    assert verify_password(plain_password, hashed) is True
    assert verify_password("WrongPassword", hashed) is False


def test_create_and_verify_access_token():
    """Test access token creation and verification."""
    from core.security import create_access_token, verify_token

    test_data = {"sub": "test-user-id", "user_type": "student"}
    token = create_access_token(test_data)

    # Verify token
    payload = verify_token(token, "access")
    assert payload is not None
    assert payload["sub"] == "test-user-id"
    assert payload["user_type"] == "student"
    assert payload["type"] == "access"
    assert "exp" in payload
    assert "iat" in payload


def test_verify_expired_token():
    """Test that expired tokens fail verification."""
    from core.security import create_access_token, verify_token

    # Create token with negative expiration (already expired)
    token = create_access_token(
        {"sub": "test-user-id", "user_type": "student"},
        expires_delta=timedelta(seconds=-10)
    )

    # Should fail verification
    payload = verify_token(token, "access")
    assert payload is None

