"""
Tests for jobs endpoints.
"""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta

from models.job import Job
from models.job_skill import JobSkill
from models.employer import Employer


@pytest.mark.asyncio
async def test_create_job_success(
    client: AsyncClient,
    db_session: AsyncSession,
    test_employer: Employer,
    employer_token: str
):
    """Test successful job creation"""
    job_data = {
        "title": "Software Engineer Intern",
        "description": "We are looking for a talented software engineering intern to join our team. Required skills: Python, FastAPI, React.",
        "job_type": "internship",
        "location": "Bangalore",
        "remote_allowed": True,
        "salary_min": 15000,
        "salary_max": 25000,
        "experience_required": 0,
        "openings": 2,
        "application_deadline": (datetime.utcnow() + timedelta(days=30)).date().isoformat(),
        "skills": [
            {
                "skill_name": "Python",
                "importance": "required",
                "min_proficiency": 3
            },
            {
                "skill_name": "FastAPI",
                "importance": "required",
                "min_proficiency": 2
            },
            {
                "skill_name": "React",
                "importance": "preferred",
                "min_proficiency": None
            }
        ]
    }
    
    response = await client.post(
        "/api/jobs",
        json=job_data,
        headers={"Authorization": f"Bearer {employer_token}"}
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == job_data["title"]
    assert data["employer_id"] == test_employer.id
    assert data["status"] == "draft"
    assert len(data["skills"]) == 3


@pytest.mark.asyncio
async def test_create_job_without_skills_auto_extracts(
    client: AsyncClient,
    db_session: AsyncSession,
    test_employer: Employer,
    employer_token: str
):
    """Test job creation without skills triggers auto-extraction"""
    job_data = {
        "title": "Data Scientist",
        "description": "Looking for a data scientist with expertise in Python, Machine Learning, TensorFlow, and statistical analysis.",
        "job_type": "full_time",
        "location": "Mumbai",
        "remote_allowed": False,
        "salary_min": 50000,
        "salary_max": 80000,
        "experience_required": 12,
        "openings": 1
    }
    
    response = await client.post(
        "/api/jobs",
        json=job_data,
        headers={"Authorization": f"Bearer {employer_token}"}
    )
    
    assert response.status_code == 201
    data = response.json()
    # Should have auto-extracted skills from description
    assert len(data["skills"]) > 0


@pytest.mark.asyncio
async def test_create_job_unauthorized(client: AsyncClient):
    """Test job creation without authentication"""
    job_data = {
        "title": "Test Job",
        "description": "Test description",
        "job_type": "internship",
        "openings": 1
    }
    
    response = await client.post("/api/jobs", json=job_data)
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_job_success(
    client: AsyncClient,
    db_session: AsyncSession,
    test_employer: Employer
):
    """Test getting a job by ID"""
    # Create a job
    job = Job(
        employer_id=test_employer.id,
        title="Backend Developer",
        description="Backend development position",
        job_type="full_time",
        location="Delhi",
        remote_allowed=True,
        salary_min=40000,
        salary_max=60000,
        experience_required=24,
        openings=1,
        status="active"
    )
    db_session.add(job)
    await db_session.commit()
    await db_session.refresh(job)
    
    response = await client.get(f"/api/jobs/{job.id}")
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == job.id
    assert data["title"] == "Backend Developer"
    # View count should be incremented
    await db_session.refresh(job)
    assert job.views_count == 1


@pytest.mark.asyncio
async def test_get_job_not_found(client: AsyncClient):
    """Test getting a non-existent job"""
    response = await client.get("/api/jobs/non-existent-id")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_job_success(
    client: AsyncClient,
    db_session: AsyncSession,
    test_employer: Employer,
    employer_token: str
):
    """Test updating a job"""
    # Create a job
    job = Job(
        employer_id=test_employer.id,
        title="Original Title",
        description="Original description",
        job_type="internship",
        openings=1,
        status="draft"
    )
    db_session.add(job)
    await db_session.commit()
    await db_session.refresh(job)
    
    # Update the job
    update_data = {
        "title": "Updated Title",
        "status": "active",
        "skills": [
            {
                "skill_name": "Java",
                "importance": "required",
                "min_proficiency": 4
            }
        ]
    }
    
    response = await client.put(
        f"/api/jobs/{job.id}",
        json=update_data,
        headers={"Authorization": f"Bearer {employer_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Title"
    assert data["status"] == "active"
    assert len(data["skills"]) == 1
    assert data["skills"][0]["skill_name"] == "Java"


@pytest.mark.asyncio
async def test_update_job_unauthorized_different_employer(
    client: AsyncClient,
    db_session: AsyncSession,
    test_employer: Employer
):
    """Test updating a job by a different employer"""
    from core.security import hash_password
    
    # Create another employer
    other_employer = Employer(
        email="other@example.com",
        password_hash=hash_password("TestPass123!"),
        company_name="Other Company",
        industry="IT"
    )
    db_session.add(other_employer)
    await db_session.commit()
    await db_session.refresh(other_employer)
    
    # Create a job owned by other_employer
    job = Job(
        employer_id=other_employer.id,
        title="Other's Job",
        description="Description",
        job_type="full_time",
        openings=1
    )
    db_session.add(job)
    await db_session.commit()
    await db_session.refresh(job)
    
    # Try to update with test_employer's token
    from core.security import create_access_token
    employer_token = create_access_token(
        data={"sub": test_employer.id, "user_type": "employer"}
    )
    
    update_data = {"title": "Hacked Title"}
    response = await client.put(
        f"/api/jobs/{job.id}",
        json=update_data,
        headers={"Authorization": f"Bearer {employer_token}"}
    )
    
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_delete_job_success(
    client: AsyncClient,
    db_session: AsyncSession,
    test_employer: Employer,
    employer_token: str
):
    """Test soft deleting a job"""
    # Create a job
    job = Job(
        employer_id=test_employer.id,
        title="Job to Delete",
        description="Will be deleted",
        job_type="internship",
        openings=1,
        status="active"
    )
    db_session.add(job)
    await db_session.commit()
    await db_session.refresh(job)
    
    response = await client.delete(
        f"/api/jobs/{job.id}",
        headers={"Authorization": f"Bearer {employer_token}"}
    )
    
    assert response.status_code == 204
    
    # Verify soft delete (status changed to 'closed')
    await db_session.refresh(job)
    assert job.status == "closed"


@pytest.mark.asyncio
async def test_list_jobs_with_filters(
    client: AsyncClient,
    db_session: AsyncSession,
    test_employer: Employer
):
    """Test listing jobs with various filters"""
    # Create multiple jobs
    jobs = [
        Job(
            employer_id=test_employer.id,
            title="Python Developer",
            description="Python job",
            job_type="full_time",
            location="Bangalore",
            remote_allowed=True,
            salary_min=50000,
            salary_max=70000,
            openings=1,
            status="active"
        ),
        Job(
            employer_id=test_employer.id,
            title="Java Developer",
            description="Java job",
            job_type="internship",
            location="Mumbai",
            remote_allowed=False,
            salary_min=20000,
            salary_max=30000,
            openings=2,
            status="active"
        ),
        Job(
            employer_id=test_employer.id,
            title="Remote React Developer",
            description="React job",
            job_type="full_time",
            location="Pune",
            remote_allowed=True,
            salary_min=60000,
            salary_max=80000,
            openings=1,
            status="active"
        )
    ]
    
    for job in jobs:
        db_session.add(job)
    await db_session.commit()
    
    # Test: List all active jobs
    response = await client.get("/api/jobs")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 3
    assert len(data["jobs"]) == 3
    
    # Test: Filter by job_type
    response = await client.get("/api/jobs?job_type=internship")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["jobs"][0]["title"] == "Java Developer"
    
    # Test: Filter by remote_only
    response = await client.get("/api/jobs?remote_only=true")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 2
    
    # Test: Filter by location
    response = await client.get("/api/jobs?location=Bangalore")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["jobs"][0]["location"] == "Bangalore"
    
    # Test: Search by title
    response = await client.get("/api/jobs?search_query=Python")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert "Python" in data["jobs"][0]["title"]
    
    # Test: Salary filters
    response = await client.get("/api/jobs?min_salary=50000")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 2  # Python and React jobs


@pytest.mark.asyncio
async def test_list_jobs_with_skills_filter_all(
    client: AsyncClient,
    db_session: AsyncSession,
    test_employer: Employer
):
    """Test listing jobs filtered by skills (must have ALL specified skills)"""
    # Create jobs with specific skills
    job1 = Job(
        employer_id=test_employer.id,
        title="Full Stack Developer",
        description="Full stack position",
        job_type="full_time",
        openings=1,
        status="active"
    )
    db_session.add(job1)
    await db_session.flush()
    
    # Add skills to job1
    skills1 = [
        JobSkill(job_id=job1.id, skill_name="Python", importance="required"),
        JobSkill(job_id=job1.id, skill_name="React", importance="required"),
        JobSkill(job_id=job1.id, skill_name="PostgreSQL", importance="preferred")
    ]
    for skill in skills1:
        db_session.add(skill)
    
    job2 = Job(
        employer_id=test_employer.id,
        title="Backend Developer",
        description="Backend position",
        job_type="full_time",
        openings=1,
        status="active"
    )
    db_session.add(job2)
    await db_session.flush()
    
    # Add skills to job2 (only Python, no React)
    skills2 = [
        JobSkill(job_id=job2.id, skill_name="Python", importance="required"),
        JobSkill(job_id=job2.id, skill_name="Django", importance="required")
    ]
    for skill in skills2:
        db_session.add(skill)
    
    await db_session.commit()
    
    # Search for jobs with both Python AND React
    response = await client.get("/api/jobs?skills=Python,React")
    assert response.status_code == 200
    data = response.json()
    # Only job1 has both Python and React
    assert data["total"] == 1
    assert data["jobs"][0]["title"] == "Full Stack Developer"


@pytest.mark.asyncio
async def test_list_jobs_pagination(
    client: AsyncClient,
    db_session: AsyncSession,
    test_employer: Employer
):
    """Test job listing pagination"""
    # Create 25 jobs
    for i in range(25):
        job = Job(
            employer_id=test_employer.id,
            title=f"Job {i}",
            description=f"Description {i}",
            job_type="full_time",
            openings=1,
            status="active"
        )
        db_session.add(job)
    await db_session.commit()
    
    # Test: First page (default page_size=20)
    response = await client.get("/api/jobs?page=1&page_size=20")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 25
    assert len(data["jobs"]) == 20
    assert data["page"] == 1
    assert data["total_pages"] == 2
    
    # Test: Second page
    response = await client.get("/api/jobs?page=2&page_size=20")
    assert response.status_code == 200
    data = response.json()
    assert len(data["jobs"]) == 5
    assert data["page"] == 2


@pytest.mark.asyncio
async def test_get_employer_jobs(
    client: AsyncClient,
    db_session: AsyncSession,
    test_employer: Employer,
    employer_token: str
):
    """Test getting employer's own jobs"""
    # Create jobs for employer
    jobs = [
        Job(
            employer_id=test_employer.id,
            title="Job 1",
            description="Desc 1",
            job_type="full_time",
            openings=1,
            status="active"
        ),
        Job(
            employer_id=test_employer.id,
            title="Job 2",
            description="Desc 2",
            job_type="internship",
            openings=2,
            status="draft"
        )
    ]
    
    for job in jobs:
        db_session.add(job)
    await db_session.commit()
    
    # Test the new canonical endpoint
    response = await client.get(
        "/api/employers/me/jobs",
        headers={"Authorization": f"Bearer {employer_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    # Should include all statuses (not just active)
    statuses = {job["status"] for job in data}
    assert "active" in statuses
    assert "draft" in statuses


@pytest.mark.asyncio
async def test_get_employer_jobs_deprecated_endpoint(
    client: AsyncClient,
    db_session: AsyncSession,
    test_employer: Employer,
    employer_token: str
):
    """Test the deprecated employer jobs endpoint still works"""
    # Create a job
    job = Job(
        employer_id=test_employer.id,
        title="Test Job",
        description="Description",
        job_type="full_time",
        openings=1,
        status="active"
    )
    db_session.add(job)
    await db_session.commit()
    
    # Test the deprecated endpoint
    response = await client.get(
        "/api/jobs/employer/me/jobs",
        headers={"Authorization": f"Bearer {employer_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1

