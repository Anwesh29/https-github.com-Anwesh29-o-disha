"""
Pytest configuration and fixtures for testing.
"""

import pytest
import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.engine import make_url

from database import Base, get_db
from main import app
from models.college import College
from models.student import Student
from models.employer import Employer
from models.university_admin import UniversityAdmin
from models.job import Job
from models.application import Application
from core.security import hash_password, create_access_token
from config import settings
import uuid
from datetime import datetime

# Create test database URL by parsing and modifying the database name
url = make_url(settings.DATABASE_URL)
test_url = url.set(database=f"{url.database}_test")

# Ensure async driver (asyncpg) is used
TEST_DATABASE_URL = str(test_url)
if "postgresql://" in TEST_DATABASE_URL and "postgresql+asyncpg://" not in TEST_DATABASE_URL:
    TEST_DATABASE_URL = TEST_DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://")

# Create test engine
test_engine = create_async_engine(TEST_DATABASE_URL, echo=False)


@pytest_asyncio.fixture(scope="function")
async def db_session() -> AsyncSession:
    """
    Fixture that provides a clean database session for each test.
    Creates all tables before the test and drops them after.
    """
    # Create all tables
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Create session factory
    TestSessionLocal = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False
    )

    # Provide session to test
    async with TestSessionLocal() as session:
        yield session

    # Drop all tables after test
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
def override_get_db(db_session: AsyncSession):
    """
    Fixture that overrides the get_db dependency in the FastAPI app.
    """
    async def _override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    yield
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def client(override_get_db) -> AsyncClient:
    """
    Fixture that provides an async HTTP client for testing endpoints.
    """
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


@pytest_asyncio.fixture
async def test_college(db_session: AsyncSession) -> College:
    """
    Fixture that provides a test college for student registration tests.
    """
    college = College(
        name="Test Engineering College",
        bput_code="TEST001",
        city="Bhubaneswar",
        district="Khordha",
        subscription_tier="professional"
    )
    db_session.add(college)
    await db_session.commit()
    await db_session.refresh(college)
    return college


@pytest_asyncio.fixture
async def test_student(db_session: AsyncSession, test_college: College) -> Student:
    """
    Fixture that provides a test student for authentication tests.
    Password: TestPass123!
    """
    student = Student(
        email="test.student@example.com",
        password_hash=hash_password("TestPass123!"),
        first_name="Test",
        last_name="Student",
        college_id=test_college.id,
        branch="Computer Science and Engineering",
        year=3,
        phone="+91-9876543210"
    )
    db_session.add(student)
    await db_session.commit()
    await db_session.refresh(student)
    return student


@pytest_asyncio.fixture
async def test_employer(db_session: AsyncSession) -> Employer:
    """
    Fixture that provides a test employer for authentication tests.
    Password: TestPass123!
    """
    employer = Employer(
        email="test.employer@example.com",
        password_hash=hash_password("TestPass123!"),
        company_name="Test Tech Corp",
        industry="Information Technology",
        company_size="medium"
    )
    db_session.add(employer)
    await db_session.commit()
    await db_session.refresh(employer)
    return employer


@pytest.fixture
def student_token(test_student: Student) -> str:
    """
    Fixture that provides a valid access token for test student.
    """
    return create_access_token(
        data={"sub": test_student.id, "user_type": "student"}
    )


@pytest.fixture
def employer_token(test_employer: Employer) -> str:
    """
    Fixture that provides a valid access token for test employer.
    """
    return create_access_token(
        data={"sub": test_employer.id, "user_type": "employer"}
    )


@pytest_asyncio.fixture
async def test_university_admin(db_session: AsyncSession, test_college: College) -> UniversityAdmin:
    """
    Fixture that provides a test university admin for authentication tests.
    Password: TestPass123!
    """
    admin = UniversityAdmin(
        email="admin@college.edu",
        password_hash=hash_password("TestPass123!"),
        first_name="Test",
        last_name="Admin",
        college_id=test_college.id,
        designation="Placement Officer",
        role="placement_officer",
        is_active=True
    )
    db_session.add(admin)
    await db_session.commit()
    await db_session.refresh(admin)
    return admin


@pytest.fixture
def university_admin_token(test_university_admin: UniversityAdmin) -> str:
    """
    Fixture that provides a valid access token for test university admin.
    """
    return create_access_token(
        data={"sub": test_university_admin.id, "user_type": "university_admin"}
    )


# Helper functions for creating test data
async def create_test_student(
    db_session: AsyncSession, 
    email: str = "student@test.com",
    college_id: str = None
) -> Student:
    """Helper to create a test student."""
    if not college_id:
        college = College(
            name="Test College",
            bput_code="TEST001",
            city="Test City",
            district="Test District",
            subscription_tier="basic"
        )
        db_session.add(college)
        await db_session.commit()
        await db_session.refresh(college)
        college_id = college.id
    
    student = Student(
        id=str(uuid.uuid4()),
        email=email,
        password_hash=hash_password("TestPass123!"),
        first_name="Test",
        last_name="Student",
        college_id=college_id,
        branch="Computer Science",
        year=3
    )
    db_session.add(student)
    await db_session.commit()
    await db_session.refresh(student)
    return student


async def create_test_employer(
    db_session: AsyncSession,
    email: str = "employer@test.com"
) -> Employer:
    """Helper to create a test employer."""
    employer = Employer(
        id=str(uuid.uuid4()),
        email=email,
        password_hash=hash_password("TestPass123!"),
        company_name="Test Corp",
        industry="Technology",
        company_size="medium"
    )
    db_session.add(employer)
    await db_session.commit()
    await db_session.refresh(employer)
    return employer


async def create_test_job(
    db_session: AsyncSession,
    employer_id: str,
    title: str = "Test Job",
    status: str = "active"
) -> Job:
    """Helper to create a test job."""
    job = Job(
        id=str(uuid.uuid4()),
        employer_id=employer_id,
        title=title,
        job_type="full-time",
        location="Test Location",
        description="Test job description",
        requirements="Test requirements",
        status=status,
        salary_min=50000,
        salary_max=100000,
        created_at=datetime.utcnow()
    )
    db_session.add(job)
    await db_session.commit()
    await db_session.refresh(job)
    return job


async def create_test_application(
    db_session: AsyncSession,
    student_id: str,
    job_id: str,
    status: str = "applied"
) -> Application:
    """Helper to create a test application."""
    application = Application(
        id=str(uuid.uuid4()),
        student_id=student_id,
        job_id=job_id,
        status=status,
        cover_letter="Test cover letter",
        match_score=75,
        applied_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    db_session.add(application)
    await db_session.commit()
    await db_session.refresh(application)
    return application


async def create_test_placement_outcome(
    db_session: AsyncSession,
    student_id: str,
    placement_year: int = 2024,
    placed: bool = True,
    salary_lpa: float = 5.0
) -> "PlacementOutcome":
    """
    Helper to create a test placement outcome.
    
    Note: Due to unique constraint (student_id, placement_year), each student
    can have only ONE placement outcome per year. This helper ensures test data
    respects this constraint.
    
    Args:
        db_session: Database session
        student_id: ID of the student
        placement_year: Year of placement (default: 2024)
        placed: Whether student was placed (default: True)
        salary_lpa: Salary in lakhs per annum (default: 5.0, ignored if placed=False)
    
    Returns:
        PlacementOutcome instance
    """
    from models.placement_outcome import PlacementOutcome
    
    placement = PlacementOutcome(
        id=str(uuid.uuid4()),
        student_id=student_id,
        company_name="Test Corp" if placed else "N/A",
        job_title="Software Engineer" if placed else "N/A",
        salary_lpa=salary_lpa if placed else 0.0,
        placement_type="campus_placement",
        placed=placed,
        placement_year=placement_year,
        created_at=datetime.utcnow()
    )
    db_session.add(placement)
    await db_session.commit()
    await db_session.refresh(placement)
    return placement
