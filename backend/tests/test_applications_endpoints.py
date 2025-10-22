"""
Tests for applications endpoints.
"""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock, patch

from models.job import Job
from models.application import Application
from models.employer import Employer
from models.student import Student


@pytest.mark.asyncio
async def test_apply_to_job_success(
    client: AsyncClient,
    db_session: AsyncSession,
    test_student: Student,
    test_employer: Employer,
    student_token: str
):
    """Test successful job application"""
    # Create a job
    job = Job(
        employer_id=test_employer.id,
        title="Software Engineer",
        description="Great opportunity",
        job_type="full_time",
        location="Bangalore",
        openings=1,
        status="active"
    )
    db_session.add(job)
    await db_session.commit()
    await db_session.refresh(job)
    
    # Apply to the job
    app_data = {
        "job_id": job.id,
        "cover_letter": "I am very interested in this position...",
        "use_ai_cover_letter": False
    }
    
    response = await client.post(
        "/api/applications",
        json=app_data,
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["student_id"] == test_student.id
    assert data["job_id"] == job.id
    assert data["status"] == "applied"
    assert data["cover_letter"] == app_data["cover_letter"]
    
    # Verify job applications_count increased
    await db_session.refresh(job)
    assert job.applications_count == 1


@pytest.mark.asyncio
async def test_apply_with_ai_cover_letter(
    client: AsyncClient,
    db_session: AsyncSession,
    test_student: Student,
    test_employer: Employer,
    student_token: str
):
    """Test application with AI-generated cover letter"""
    # Create a job
    job = Job(
        employer_id=test_employer.id,
        title="Data Analyst",
        description="Analyze data and create insights",
        job_type="internship",
        location="Mumbai",
        openings=1,
        status="active"
    )
    db_session.add(job)
    await db_session.commit()
    await db_session.refresh(job)
    
    # Mock the cover letter generator
    mock_cover_letter = "AI-generated cover letter for the position..."
    
    with patch("services.cover_letter_generator.CoverLetterGenerator.generate_cover_letter", new_callable=AsyncMock) as mock_gen:
        mock_gen.return_value = mock_cover_letter
        
        # Apply with AI cover letter
        app_data = {
            "job_id": job.id,
            "use_ai_cover_letter": True,
            "custom_notes": "I have experience in data analysis"
        }
        
        response = await client.post(
            "/api/applications",
            json=app_data,
            headers={"Authorization": f"Bearer {student_token}"}
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["cover_letter"] == mock_cover_letter
        mock_gen.assert_called_once()


@pytest.mark.asyncio
async def test_apply_duplicate_prevention(
    client: AsyncClient,
    db_session: AsyncSession,
    test_student: Student,
    test_employer: Employer,
    student_token: str
):
    """Test that duplicate applications are prevented"""
    # Create a job
    job = Job(
        employer_id=test_employer.id,
        title="Frontend Developer",
        description="Build UIs",
        job_type="full_time",
        openings=1,
        status="active"
    )
    db_session.add(job)
    await db_session.commit()
    await db_session.refresh(job)
    
    # Create an existing application
    existing_app = Application(
        student_id=test_student.id,
        job_id=job.id,
        status="applied"
    )
    db_session.add(existing_app)
    await db_session.commit()
    
    # Try to apply again
    app_data = {
        "job_id": job.id,
        "use_ai_cover_letter": False
    }
    
    response = await client.post(
        "/api/applications",
        json=app_data,
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 400
    assert "already applied" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_apply_to_inactive_job(
    client: AsyncClient,
    db_session: AsyncSession,
    test_student: Student,
    test_employer: Employer,
    student_token: str
):
    """Test that applying to inactive job is prevented"""
    # Create a closed job
    job = Job(
        employer_id=test_employer.id,
        title="Closed Position",
        description="No longer accepting applications",
        job_type="full_time",
        openings=0,
        status="closed"
    )
    db_session.add(job)
    await db_session.commit()
    await db_session.refresh(job)
    
    # Try to apply
    app_data = {
        "job_id": job.id,
        "use_ai_cover_letter": False
    }
    
    response = await client.post(
        "/api/applications",
        json=app_data,
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 400
    assert "no longer accepting" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_apply_to_nonexistent_job(
    client: AsyncClient,
    test_student: Student,
    student_token: str
):
    """Test applying to non-existent job"""
    app_data = {
        "job_id": "non-existent-job-id",
        "use_ai_cover_letter": False
    }
    
    response = await client.post(
        "/api/applications",
        json=app_data,
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_my_applications(
    client: AsyncClient,
    db_session: AsyncSession,
    test_student: Student,
    test_employer: Employer,
    student_token: str
):
    """Test getting student's applications with nested job details"""
    # Create jobs
    job1 = Job(
        employer_id=test_employer.id,
        title="Backend Engineer",
        description="Backend development",
        job_type="full_time",
        location="Bangalore",
        salary_min=50000,
        salary_max=70000,
        openings=1,
        status="active"
    )
    job2 = Job(
        employer_id=test_employer.id,
        title="Frontend Engineer",
        description="Frontend development",
        job_type="internship",
        location="Mumbai",
        salary_min=20000,
        salary_max=30000,
        openings=1,
        status="active"
    )
    db_session.add_all([job1, job2])
    await db_session.commit()
    await db_session.refresh(job1)
    await db_session.refresh(job2)
    
    # Create applications
    app1 = Application(
        student_id=test_student.id,
        job_id=job1.id,
        status="applied",
        cover_letter="Cover letter 1"
    )
    app2 = Application(
        student_id=test_student.id,
        job_id=job2.id,
        status="screening",
        cover_letter="Cover letter 2"
    )
    db_session.add_all([app1, app2])
    await db_session.commit()
    
    # Get my applications
    response = await client.get(
        "/api/applications/me",
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    
    # Verify nested job details are included
    for app in data:
        assert "job" in app
        assert "id" in app["job"]
        assert "title" in app["job"]
        assert "employer_company_name" in app["job"]
        assert app["job"]["employer_company_name"] == test_employer.company_name


@pytest.mark.asyncio
async def test_get_application_by_id(
    client: AsyncClient,
    db_session: AsyncSession,
    test_student: Student,
    test_employer: Employer,
    student_token: str
):
    """Test getting a specific application by ID"""
    # Create a job and application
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
    await db_session.refresh(job)
    
    app = Application(
        student_id=test_student.id,
        job_id=job.id,
        status="applied",
        cover_letter="My cover letter"
    )
    db_session.add(app)
    await db_session.commit()
    await db_session.refresh(app)
    
    # Get the application
    response = await client.get(
        f"/api/applications/{app.id}",
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == app.id
    assert data["cover_letter"] == "My cover letter"


@pytest.mark.asyncio
async def test_get_application_unauthorized(
    client: AsyncClient,
    db_session: AsyncSession,
    test_student: Student,
    test_employer: Employer
):
    """Test that student cannot view another student's application"""
    from core.security import hash_password
    
    # Create another student
    other_student = Student(
        email="other.student@example.com",
        password_hash=hash_password("TestPass123!"),
        first_name="Other",
        last_name="Student",
        college_id=test_student.college_id,
        branch="Computer Science",
        year=2,
        phone="+91-9876543211"
    )
    db_session.add(other_student)
    await db_session.commit()
    await db_session.refresh(other_student)
    
    # Create a job and application for other_student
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
    await db_session.refresh(job)
    
    app = Application(
        student_id=other_student.id,
        job_id=job.id,
        status="applied"
    )
    db_session.add(app)
    await db_session.commit()
    await db_session.refresh(app)
    
    # Try to access with test_student's token
    from core.security import create_access_token
    student_token = create_access_token(
        data={"sub": test_student.id, "user_type": "student"}
    )
    
    response = await client.get(
        f"/api/applications/{app.id}",
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_generate_cover_letter_preview(
    client: AsyncClient,
    db_session: AsyncSession,
    test_student: Student,
    test_employer: Employer,
    student_token: str
):
    """Test generating cover letter without submitting application"""
    # Create a job
    job = Job(
        employer_id=test_employer.id,
        title="ML Engineer",
        description="Machine learning position",
        job_type="full_time",
        location="Hyderabad",
        openings=1,
        status="active"
    )
    db_session.add(job)
    await db_session.commit()
    await db_session.refresh(job)
    
    # Mock the cover letter generator
    mock_cover_letter = "Generated cover letter preview..."
    
    with patch("services.cover_letter_generator.CoverLetterGenerator.generate_cover_letter", new_callable=AsyncMock) as mock_gen:
        mock_gen.return_value = mock_cover_letter
        
        # Generate cover letter
        request_data = {
            "job_id": job.id,
            "custom_notes": "I have relevant experience in ML"
        }
        
        response = await client.post(
            "/api/applications/generate-cover-letter",
            json=request_data,
            headers={"Authorization": f"Bearer {student_token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["cover_letter"] == mock_cover_letter
        assert data["job_title"] == job.title
        assert data["company_name"] == test_employer.company_name


@pytest.mark.asyncio
async def test_get_job_applications_employer(
    client: AsyncClient,
    db_session: AsyncSession,
    test_student: Student,
    test_employer: Employer,
    employer_token: str
):
    """Test employer viewing applications for their job"""
    # Create a job
    job = Job(
        employer_id=test_employer.id,
        title="DevOps Engineer",
        description="DevOps position",
        job_type="full_time",
        openings=2,
        status="active"
    )
    db_session.add(job)
    await db_session.commit()
    await db_session.refresh(job)
    
    # Create applications
    app1 = Application(
        student_id=test_student.id,
        job_id=job.id,
        status="applied",
        match_score=85,
        cover_letter="I am interested..."
    )
    db_session.add(app1)
    await db_session.commit()
    
    # Get applications for the job (new canonical endpoint)
    response = await client.get(
        f"/api/jobs/{job.id}/applications",
        headers={"Authorization": f"Bearer {employer_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["student_id"] == test_student.id
    assert data[0]["student_first_name"] == test_student.first_name
    assert data[0]["student_last_name"] == test_student.last_name
    assert data[0]["match_score"] == 85
    
    # Verify viewed_by_employer flag was set
    await db_session.refresh(app1)
    assert app1.viewed_by_employer is True
    assert app1.viewed_at is not None


@pytest.mark.asyncio
async def test_get_job_applications_deprecated_endpoint(
    client: AsyncClient,
    db_session: AsyncSession,
    test_student: Student,
    test_employer: Employer,
    employer_token: str
):
    """Test deprecated applications endpoint still works"""
    # Create a job and application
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
    await db_session.refresh(job)
    
    app = Application(
        student_id=test_student.id,
        job_id=job.id,
        status="applied"
    )
    db_session.add(app)
    await db_session.commit()
    
    # Test deprecated endpoint
    response = await client.get(
        f"/api/applications/jobs/{job.id}/applications",
        headers={"Authorization": f"Bearer {employer_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1


@pytest.mark.asyncio
async def test_get_job_applications_unauthorized_employer(
    client: AsyncClient,
    db_session: AsyncSession,
    test_student: Student,
    test_employer: Employer
):
    """Test that employer cannot view applications for other employer's job"""
    from core.security import hash_password, create_access_token
    
    # Create another employer
    other_employer = Employer(
        email="other.employer@example.com",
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
        openings=1,
        status="active"
    )
    db_session.add(job)
    await db_session.commit()
    await db_session.refresh(job)
    
    # Try to access with test_employer's token
    employer_token = create_access_token(
        data={"sub": test_employer.id, "user_type": "employer"}
    )
    
    response = await client.get(
        f"/api/jobs/{job.id}/applications",
        headers={"Authorization": f"Bearer {employer_token}"}
    )
    
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_applications_ordered_by_match_score(
    client: AsyncClient,
    db_session: AsyncSession,
    test_employer: Employer,
    employer_token: str
):
    """Test that applications are ordered by match_score then applied_at"""
    from core.security import hash_password
    
    # Create multiple students
    students = []
    for i in range(3):
        student = Student(
            email=f"student{i}@example.com",
            password_hash=hash_password("TestPass123!"),
            first_name=f"Student{i}",
            last_name="Test",
            college_id=None,
            branch="CSE",
            year=3,
            phone=f"+91-987654321{i}"
        )
        db_session.add(student)
        students.append(student)
    
    await db_session.commit()
    for s in students:
        await db_session.refresh(s)
    
    # Create a job
    job = Job(
        employer_id=test_employer.id,
        title="Software Engineer",
        description="Description",
        job_type="full_time",
        openings=3,
        status="active"
    )
    db_session.add(job)
    await db_session.commit()
    await db_session.refresh(job)
    
    # Create applications with different match scores
    apps = [
        Application(student_id=students[0].id, job_id=job.id, status="applied", match_score=70),
        Application(student_id=students[1].id, job_id=job.id, status="applied", match_score=90),
        Application(student_id=students[2].id, job_id=job.id, status="applied", match_score=85),
    ]
    for app in apps:
        db_session.add(app)
    await db_session.commit()
    
    # Get applications
    response = await client.get(
        f"/api/jobs/{job.id}/applications",
        headers={"Authorization": f"Bearer {employer_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    # Should be ordered by match_score DESC
    assert data[0]["match_score"] == 90
    assert data[1]["match_score"] == 85
    assert data[2]["match_score"] == 70

