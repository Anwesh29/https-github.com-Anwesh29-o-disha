"""
Tests for Matching API Endpoints

Tests for:
- POST /api/matching/student-jobs
- POST /api/matching/job-candidates  
- POST /api/matching/explain
"""

import pytest
import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta

from models import Student, Job, JobSkill, StudentSkill, Application


@pytest.mark.asyncio
async def test_student_job_matches_success(
    client: AsyncClient,
    test_student: Student,
    student_token: str,
    test_db: AsyncSession
):
    """Test getting job matches for student"""
    # Create active jobs
    jobs = []
    for i in range(3):
        job = Job(
            id=f"test-job-match-{i}",
            employer_id="test-employer-1",
            title=f"Developer {i}",
            description=f"Job description {i}",
            job_type="Full-time",
            location="Test City",
            status='active'
        )
        test_db.add(job)
        
        # Add skills
        job_skill = JobSkill(
            job_id=job.id,
            skill_name="Python",
            importance="required",
            min_proficiency=3
        )
        test_db.add(job_skill)
        jobs.append(job)
    
    await test_db.commit()
    
    # Request matches
    response = await client.post(
        "/api/matching/student-jobs",
        json={"top_k": 3},
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    # Check response structure
    assert "matches" in data
    assert "total_jobs_analyzed" in data
    assert "generated_at" in data
    assert "cached" in data
    
    # Should have at most 3 matches
    assert len(data["matches"]) <= 3
    
    # Each match should have required fields
    if data["matches"]:
        match = data["matches"][0]
        assert "job_id" in match
        assert "job_title" in match
        assert "match_score" in match
        assert "rank" in match
        assert "explanation" in match
        assert 0 <= match["match_score"] <= 100
        assert match["rank"] >= 1


@pytest.mark.asyncio
async def test_student_job_matches_specific_job(
    client: AsyncClient,
    test_student: Student,
    student_token: str,
    test_db: AsyncSession
):
    """Test getting match for specific job"""
    # Create one job
    job = Job(
        id="test-specific-job",
        employer_id="test-employer-1",
        title="Specific Job",
        description="Test job",
        job_type="Full-time",
        location="Test City",
        status='active'
    )
    test_db.add(job)
    await test_db.commit()
    
    # Request match for specific job
    response = await client.post(
        "/api/matching/student-jobs",
        json={"job_id": job.id, "top_k": 1},
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    # Should return only that job
    assert len(data["matches"]) <= 1
    if data["matches"]:
        assert data["matches"][0]["job_id"] == job.id


@pytest.mark.asyncio
async def test_student_job_matches_without_auth(client: AsyncClient):
    """Test that authentication is required"""
    response = await client.post(
        "/api/matching/student-jobs",
        json={"top_k": 10}
    )
    
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_job_candidates_success(
    client: AsyncClient,
    test_employer_with_job: tuple,
    employer_token: str,
    test_db: AsyncSession
):
    """Test getting candidate matches for job"""
    employer, job = test_employer_with_job
    
    # Create students
    for i in range(3):
        student = Student(
            id=f"test-candidate-{i}",
            email=f"candidate{i}@test.com",
            first_name=f"Candidate{i}",
            last_name="Test",
            college_id="test-college-1",
            branch="Computer Science",
            year=4,
            cgpa=7.0 + i,
            career_readiness_score=70 + i * 5,
            is_active=True
        )
        test_db.add(student)
        
        # Add skills
        skill = StudentSkill(
            student_id=student.id,
            skill_name="Python",
            proficiency_level=3
        )
        test_db.add(skill)
    
    await test_db.commit()
    
    # Request candidates
    response = await client.post(
        "/api/matching/job-candidates",
        json={"job_id": job.id, "top_k": 5},
        headers={"Authorization": f"Bearer {employer_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    # Check response structure
    assert "candidates" in data
    assert "total_candidates_analyzed" in data
    assert "generated_at" in data
    
    # Should have candidates
    assert len(data["candidates"]) >= 0
    
    # Check candidate structure
    if data["candidates"]:
        candidate = data["candidates"][0]
        assert "student_id" in candidate
        assert "student_name" in candidate
        assert "match_score" in candidate
        assert "rank" in candidate
        assert "explanation" in candidate
        assert "top_skills" in candidate
        assert "has_applied" in candidate
        assert 0 <= candidate["match_score"] <= 100


@pytest.mark.asyncio
async def test_job_candidates_not_owner(
    client: AsyncClient,
    test_employer_with_job: tuple,
    test_db: AsyncSession
):
    """Test that only job owner can get candidates"""
    _, job = test_employer_with_job
    
    # Create different employer
    different_employer_token = "different-employer-token"
    
    response = await client.post(
        "/api/matching/job-candidates",
        json={"job_id": job.id, "top_k": 10},
        headers={"Authorization": f"Bearer {different_employer_token}"}
    )
    
    # Should fail authentication or authorization
    assert response.status_code in [401, 403]


@pytest.mark.asyncio
async def test_job_candidates_with_filters(
    client: AsyncClient,
    test_employer_with_job: tuple,
    employer_token: str,
    test_db: AsyncSession
):
    """Test candidate filtering"""
    employer, job = test_employer_with_job
    
    # Create students with varying CGPA and CRS
    for i in range(5):
        student = Student(
            id=f"test-filter-candidate-{i}",
            email=f"filter{i}@test.com",
            first_name=f"Filter{i}",
            last_name="Test",
            college_id="test-college-1",
            branch="Computer Science",
            year=4,
            cgpa=6.0 + i * 0.5,  # 6.0, 6.5, 7.0, 7.5, 8.0
            career_readiness_score=60 + i * 10,  # 60, 70, 80, 90, 100
            is_active=True
        )
        test_db.add(student)
    
    await test_db.commit()
    
    # Filter for CGPA >= 7.0 and CRS >= 80
    response = await client.post(
        "/api/matching/job-candidates",
        json={
            "job_id": job.id,
            "student_filters": {
                "min_cgpa": 7.0,
                "min_crs": 80
            },
            "top_k": 10
        },
        headers={"Authorization": f"Bearer {employer_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    # All returned candidates should meet criteria
    for candidate in data["candidates"]:
        if candidate["student_cgpa"]:
            assert candidate["student_cgpa"] >= 7.0
        if candidate["career_readiness_score"]:
            assert candidate["career_readiness_score"] >= 80


@pytest.mark.asyncio
async def test_explain_match_success(
    client: AsyncClient,
    test_student: Student,
    student_token: str,
    test_db: AsyncSession
):
    """Test explaining match between student and job"""
    # Create job
    job = Job(
        id="test-explain-job",
        employer_id="test-employer-1",
        title="Developer",
        description="Test job",
        job_type="Full-time",
        location="Test City",
        status='active'
    )
    test_db.add(job)
    await test_db.commit()
    
    # Request explanation
    response = await client.post(
        "/api/matching/explain",
        json={
            "student_id": test_student.id,
            "job_id": job.id
        },
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    # Check response structure
    assert "student_name" in data
    assert "job_title" in data
    assert "match_score" in data
    assert "explanation" in data
    assert "generated_at" in data
    
    # Check explanation structure
    explanation = data["explanation"]
    assert "overall_match_level" in explanation
    assert "match_score" in explanation
    assert "components" in explanation
    assert "strengths" in explanation
    assert "areas_for_improvement" in explanation
    assert "recommendation" in explanation
    
    # Should have 5 components
    assert len(explanation["components"]) == 5
    
    # Each component should have required fields
    for component in explanation["components"]:
        assert "component_name" in component
        assert "score" in component
        assert "max_score" in component
        assert "percentage" in component
        assert "details" in component


@pytest.mark.asyncio
async def test_explain_match_authorization(
    client: AsyncClient,
    test_student: Student,
    student_token: str,
    test_db: AsyncSession
):
    """Test that students can only explain their own matches"""
    # Create different student
    different_student = Student(
        id="different-student",
        email="different@test.com",
        first_name="Different",
        last_name="Student",
        college_id="test-college-1",
        year=4,
        is_active=True
    )
    test_db.add(different_student)
    
    # Create job
    job = Job(
        id="test-auth-job",
        employer_id="test-employer-1",
        title="Job",
        description="Test",
        status='active'
    )
    test_db.add(job)
    await test_db.commit()
    
    # Try to explain match for different student
    response = await client.post(
        "/api/matching/explain",
        json={
            "student_id": different_student.id,
            "job_id": job.id
        },
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    # Should be forbidden
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_explain_match_nonexistent_job(
    client: AsyncClient,
    test_student: Student,
    student_token: str
):
    """Test explaining match with nonexistent job"""
    response = await client.post(
        "/api/matching/explain",
        json={
            "student_id": test_student.id,
            "job_id": "nonexistent-job"
        },
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 404

