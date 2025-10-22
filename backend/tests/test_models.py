"""
Tests for database models.
"""

import pytest
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from models.college import College
from models.student import Student
from models.employer import Employer
from models.refresh_token import RefreshToken
from core.security import hash_password


@pytest.mark.asyncio
async def test_create_college(db_session: AsyncSession):
    """Test creating a college record."""
    college = College(
        name="Test Engineering College",
        bput_code="TEST123",
        city="Bhubaneswar",
        district="Khordha",
        subscription_tier="professional"
    )

    db_session.add(college)
    await db_session.commit()
    await db_session.refresh(college)

    # Query back from database
    result = await db_session.execute(
        select(College).where(College.id == college.id)
    )
    retrieved_college = result.scalar_one()

    assert retrieved_college.name == "Test Engineering College"
    assert retrieved_college.bput_code == "TEST123"
    assert retrieved_college.city == "Bhubaneswar"
    assert retrieved_college.subscription_tier == "professional"
    assert retrieved_college.created_at is not None
    assert retrieved_college.updated_at is not None


@pytest.mark.asyncio
async def test_create_student(db_session: AsyncSession, test_college: College):
    """Test creating a student record."""
    student = Student(
        email="student@example.com",
        password_hash=hash_password("TestPass123!"),
        first_name="John",
        last_name="Doe",
        college_id=test_college.id,
        branch="Computer Science",
        year=3,
        cgpa=8.5,
        phone="+91-9876543210"
    )

    db_session.add(student)
    await db_session.commit()
    await db_session.refresh(student)

    # Verify student fields
    assert student.email == "student@example.com"
    assert student.first_name == "John"
    assert student.branch == "Computer Science"
    assert student.year == 3
    assert student.cgpa == 8.5
    assert student.is_active is True
    assert student.profile_completeness == 0

    # Test relationship with college
    result = await db_session.execute(
        select(Student).where(Student.id == student.id)
    )
    retrieved_student = result.scalar_one()
    assert retrieved_student.college.id == test_college.id
    assert retrieved_student.college.name == test_college.name


@pytest.mark.asyncio
async def test_student_email_unique_constraint(
    db_session: AsyncSession, test_college: College
):
    """Test that student email must be unique."""
    # Create first student
    student1 = Student(
        email="duplicate@example.com",
        password_hash=hash_password("TestPass123!"),
        first_name="First",
        last_name="Student",
        college_id=test_college.id,
        branch="CSE",
        year=2
    )
    db_session.add(student1)
    await db_session.commit()

    # Try to create second student with same email
    student2 = Student(
        email="duplicate@example.com",
        password_hash=hash_password("TestPass123!"),
        first_name="Second",
        last_name="Student",
        college_id=test_college.id,
        branch="ECE",
        year=3
    )
    db_session.add(student2)

    with pytest.raises(IntegrityError):
        await db_session.commit()

    await db_session.rollback()


@pytest.mark.asyncio
async def test_create_employer(db_session: AsyncSession):
    """Test creating an employer record."""
    employer = Employer(
        email="hr@techcorp.com",
        password_hash=hash_password("TestPass123!"),
        company_name="Tech Corp Solutions",
        industry="Information Technology",
        company_size="medium",
        website="https://techcorp.com",
        contact_person_name="Jane Smith"
    )

    db_session.add(employer)
    await db_session.commit()
    await db_session.refresh(employer)

    # Verify employer fields
    assert employer.email == "hr@techcorp.com"
    assert employer.company_name == "Tech Corp Solutions"
    assert employer.industry == "Information Technology"
    assert employer.company_size == "medium"
    assert employer.verified is False
    assert employer.is_active is True
    assert employer.created_at is not None


@pytest.mark.asyncio
async def test_employer_email_unique_constraint(db_session: AsyncSession):
    """Test that employer email must be unique."""
    # Create first employer
    employer1 = Employer(
        email="duplicate@company.com",
        password_hash=hash_password("TestPass123!"),
        company_name="Company One"
    )
    db_session.add(employer1)
    await db_session.commit()

    # Try to create second employer with same email
    employer2 = Employer(
        email="duplicate@company.com",
        password_hash=hash_password("TestPass123!"),
        company_name="Company Two"
    )
    db_session.add(employer2)

    with pytest.raises(IntegrityError):
        await db_session.commit()

    await db_session.rollback()


@pytest.mark.asyncio
async def test_create_refresh_token(db_session: AsyncSession, test_student: Student):
    """Test creating a refresh token record."""
    refresh_token = RefreshToken(
        jti="test-jti-123",
        token_hash="test-hash-456",
        user_type="student",
        student_id=test_student.id,
        expires_at=datetime.utcnow() + timedelta(days=7),
        user_agent="Test Browser",
        ip_address="127.0.0.1"
    )

    db_session.add(refresh_token)
    await db_session.commit()
    await db_session.refresh(refresh_token)

    # Verify token fields
    assert refresh_token.jti == "test-jti-123"
    assert refresh_token.token_hash == "test-hash-456"
    assert refresh_token.user_type == "student"
    assert refresh_token.student_id == test_student.id
    assert refresh_token.used is False
    assert refresh_token.family_invalidated is False
    assert refresh_token.user_agent == "Test Browser"


@pytest.mark.asyncio
async def test_refresh_token_is_valid(db_session: AsyncSession, test_student: Student):
    """Test refresh token is_valid method."""
    # Create valid token
    valid_token = RefreshToken(
        jti="valid-jti",
        token_hash="valid-hash",
        user_type="student",
        student_id=test_student.id,
        expires_at=datetime.utcnow() + timedelta(days=7),
        used=False,
        family_invalidated=False
    )
    db_session.add(valid_token)
    await db_session.commit()

    assert valid_token.is_valid() is True
    assert valid_token.is_expired() is False


@pytest.mark.asyncio
async def test_refresh_token_expiration(db_session: AsyncSession, test_student: Student):
    """Test refresh token expiration logic."""
    # Create expired token
    expired_token = RefreshToken(
        jti="expired-jti",
        token_hash="expired-hash",
        user_type="student",
        student_id=test_student.id,
        expires_at=datetime.utcnow() - timedelta(days=1),  # Expired yesterday
        used=False,
        family_invalidated=False
    )
    db_session.add(expired_token)
    await db_session.commit()

    assert expired_token.is_expired() is True
    assert expired_token.is_valid() is False


@pytest.mark.asyncio
async def test_refresh_token_used_flag(db_session: AsyncSession, test_student: Student):
    """Test that used tokens are not valid."""
    used_token = RefreshToken(
        jti="used-jti",
        token_hash="used-hash",
        user_type="student",
        student_id=test_student.id,
        expires_at=datetime.utcnow() + timedelta(days=7),
        used=True,  # Already used
        family_invalidated=False
    )
    db_session.add(used_token)
    await db_session.commit()

    assert used_token.is_valid() is False


@pytest.mark.asyncio
async def test_refresh_token_cascade_delete(
    db_session: AsyncSession, test_student: Student
):
    """Test that refresh tokens are deleted when student is deleted."""
    # Create refresh token for student
    refresh_token = RefreshToken(
        jti="cascade-test-jti",
        token_hash="cascade-test-hash",
        user_type="student",
        student_id=test_student.id,
        expires_at=datetime.utcnow() + timedelta(days=7)
    )
    db_session.add(refresh_token)
    await db_session.commit()
    token_id = refresh_token.id

    # Delete student
    await db_session.delete(test_student)
    await db_session.commit()

    # Verify refresh token is also deleted
    result = await db_session.execute(
        select(RefreshToken).where(RefreshToken.id == token_id)
    )
    deleted_token = result.scalar_one_or_none()
    assert deleted_token is None


@pytest.mark.asyncio
async def test_student_college_relationship(
    db_session: AsyncSession, test_college: College
):
    """Test relationship between students and college."""
    # Create multiple students for same college
    student1 = Student(
        email="student1@example.com",
        password_hash=hash_password("Test123!"),
        first_name="Student",
        last_name="One",
        college_id=test_college.id,
        branch="CSE",
        year=2
    )
    student2 = Student(
        email="student2@example.com",
        password_hash=hash_password("Test123!"),
        first_name="Student",
        last_name="Two",
        college_id=test_college.id,
        branch="ECE",
        year=3
    )

    db_session.add(student1)
    db_session.add(student2)
    await db_session.commit()

    # Query college and check students relationship
    result = await db_session.execute(
        select(College).where(College.id == test_college.id)
    )
    college = result.scalar_one()

    # Access students relationship (note: need to refresh to load relationships)
    await db_session.refresh(college, ["students"])
    student_emails = [s.email for s in college.students]

    assert "student1@example.com" in student_emails
    assert "student2@example.com" in student_emails
    assert len(college.students) >= 2  # At least these two


@pytest.mark.asyncio
async def test_refresh_token_parent_tracking(
    db_session: AsyncSession, test_student: Student
):
    """Test refresh token family tracking with parent_jti."""
    # Create parent token
    parent_token = RefreshToken(
        jti="parent-jti",
        token_hash="parent-hash",
        user_type="student",
        student_id=test_student.id,
        expires_at=datetime.utcnow() + timedelta(days=7),
        used=True
    )
    db_session.add(parent_token)
    await db_session.commit()

    # Create child token
    child_token = RefreshToken(
        jti="child-jti",
        token_hash="child-hash",
        user_type="student",
        student_id=test_student.id,
        parent_jti="parent-jti",  # Link to parent
        expires_at=datetime.utcnow() + timedelta(days=7),
        used=False
    )
    db_session.add(child_token)
    await db_session.commit()

    assert child_token.parent_jti == parent_token.jti

