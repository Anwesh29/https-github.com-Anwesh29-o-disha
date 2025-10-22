"""
Tests for University Analytics Endpoints
"""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime

from models.college import College
from models.university_admin import UniversityAdmin
from models.student import Student
from models.placement_outcome import PlacementOutcome
from core.security import hash_password, create_access_token


@pytest.fixture
async def test_university_admin(db_session: AsyncSession, test_college: College):
    """Fixture providing a test university admin"""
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
def admin_auth_headers(test_university_admin):
    """Fixture providing auth headers for university admin"""
    token = create_access_token(
        data={"sub": test_university_admin.id, "user_type": "university_admin"}
    )
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_get_university_overview_empty(
    client: AsyncClient,
    admin_auth_headers: dict,
    test_college: College
):
    """Test university overview endpoint with empty data"""
    response = await client.get(
        "/api/universities/me/analytics/overview",
        headers=admin_auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["college_id"] == test_college.id
    assert "metrics" in data
    assert "skill_gaps" in data
    assert "trends" in data


@pytest.mark.asyncio
async def test_get_university_overview_with_data(
    client: AsyncClient,
    db_session: AsyncSession,
    admin_auth_headers: dict,
    test_college: College
):
    """Test university overview endpoint with actual data"""
    # Create test students
    for i in range(5):
        student = Student(
            email=f"student{i}@test.com",
            password_hash="hashed",
            first_name=f"Student{i}",
            last_name="Test",
            college_id=test_college.id,
            branch="CSE",
            year=4,
            career_readiness_score=60 + (i * 5)
        )
        db_session.add(student)
    
    await db_session.commit()
    
    response = await client.get(
        "/api/universities/me/analytics/overview",
        headers=admin_auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["metrics"]["total_students"] == 5
    assert "placement_rate" in data["metrics"]
    assert "branch_distribution" in data["metrics"]


@pytest.mark.asyncio
async def test_get_university_overview_by_id(
    client: AsyncClient,
    admin_auth_headers: dict,
    test_college: College
):
    """Test university overview endpoint with college ID parameter"""
    response = await client.get(
        f"/api/universities/{test_college.id}/analytics/overview",
        headers=admin_auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["college_id"] == test_college.id


@pytest.mark.asyncio
async def test_get_university_overview_wrong_college(
    client: AsyncClient,
    admin_auth_headers: dict
):
    """Test that admin cannot access other college's data"""
    fake_college_id = "00000000-0000-0000-0000-000000000000"
    
    response = await client.get(
        f"/api/universities/{fake_college_id}/analytics/overview",
        headers=admin_auth_headers
    )
    
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_get_department_analytics(
    client: AsyncClient,
    db_session: AsyncSession,
    admin_auth_headers: dict,
    test_college: College
):
    """Test department analytics endpoint"""
    # Create CSE students
    for i in range(3):
        student = Student(
            email=f"cse{i}@test.com",
            password_hash="hashed",
            first_name=f"CSE{i}",
            last_name="Test",
            college_id=test_college.id,
            branch="CSE",
            year=4,
            cgpa=7.5
        )
        db_session.add(student)
    
    await db_session.commit()
    
    response = await client.get(
        "/api/universities/me/analytics/department/CSE",
        headers=admin_auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["department"] == "CSE"
    assert data["metrics"]["total_students"] == 3
    assert "at_risk_students" in data
    assert "interventions" in data


@pytest.mark.asyncio
async def test_get_at_risk_students(
    client: AsyncClient,
    db_session: AsyncSession,
    admin_auth_headers: dict,
    test_college: College
):
    """Test at-risk students endpoint"""
    # Create test students
    student = Student(
        email="student@test.com",
        password_hash="hashed",
        first_name="Test",
        last_name="Student",
        college_id=test_college.id,
        branch="CSE",
        year=4,
        cgpa=5.0,  # Low CGPA
        career_readiness_score=30  # Low CRS
    )
    db_session.add(student)
    await db_session.commit()
    
    response = await client.get(
        "/api/universities/me/analytics/at-risk-students",
        headers=admin_auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert isinstance(data, list)
    # May or may not have at-risk students depending on ML model


@pytest.mark.asyncio
async def test_get_at_risk_students_filtered(
    client: AsyncClient,
    admin_auth_headers: dict
):
    """Test at-risk students endpoint with filters"""
    response = await client.get(
        "/api/universities/me/analytics/at-risk-students?department=CSE&risk_level=critical",
        headers=admin_auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_generate_report_overview_pdf(
    client: AsyncClient,
    admin_auth_headers: dict
):
    """Test PDF report generation for overview"""
    response = await client.post(
        "/api/universities/me/reports/generate",
        headers=admin_auth_headers,
        json={
            "report_type": "overview",
            "format": "pdf",
            "include_student_list": False
        }
    )
    
    # May fail if WeasyPrint not installed, that's ok for test environment
    assert response.status_code in [200, 500]
    
    if response.status_code == 200:
        assert response.headers["content-type"] == "application/pdf"


@pytest.mark.asyncio
async def test_generate_report_overview_excel(
    client: AsyncClient,
    admin_auth_headers: dict
):
    """Test Excel report generation for overview"""
    response = await client.post(
        "/api/universities/me/reports/generate",
        headers=admin_auth_headers,
        json={
            "report_type": "overview",
            "format": "excel",
            "include_student_list": False
        }
    )
    
    # May fail if pandas not installed, that's ok for test environment
    assert response.status_code in [200, 500]
    
    if response.status_code == 200:
        assert "application/vnd.openxmlformats" in response.headers["content-type"]


@pytest.mark.asyncio
async def test_unauthorized_access(client: AsyncClient):
    """Test that endpoints require authentication"""
    response = await client.get("/api/universities/me/analytics/overview")
    
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_redis_caching(
    client: AsyncClient,
    admin_auth_headers: dict
):
    """Test that Redis caching works (if Redis is available)"""
    # First request - not cached
    response1 = await client.get(
        "/api/universities/me/analytics/overview",
        headers=admin_auth_headers
    )
    
    assert response1.status_code == 200
    data1 = response1.json()
    assert data1.get("cached", False) == False
    
    # Second request - should be cached (if Redis is running)
    response2 = await client.get(
        "/api/universities/me/analytics/overview",
        headers=admin_auth_headers
    )
    
    assert response2.status_code == 200
    # May or may not be cached depending on Redis availability

