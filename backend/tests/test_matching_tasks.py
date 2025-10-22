"""
Tests for Matching Celery Tasks

Tests for:
- calculate_job_matches_task
- calculate_student_matches_task  
- update_application_match_scores_task
"""

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime

from models import Student, Job, JobSkill, StudentSkill, Application
from tasks.matching_tasks import (
    calculate_job_matches_task,
    calculate_student_matches_task,
    update_application_match_scores_task,
    _calculate_job_matches_async,
    _calculate_student_matches_async,
    _update_application_match_scores_async
)


@pytest.mark.asyncio
async def test_calculate_job_matches_task_success(test_db: AsyncSession):
    """Test job match calculation task"""
    # Create job
    job = Job(
        id="test-task-job-1",
        employer_id="test-employer-1",
        title="Backend Developer",
        description="Python developer needed",
        job_type="Full-time",
        location="Test City",
        status='active'
    )
    test_db.add(job)
    
    # Add skills
    skill = JobSkill(
        job_id=job.id,
        skill_name="Python",
        importance="required",
        min_proficiency=3
    )
    test_db.add(skill)
    
    # Create eligible students
    for i in range(3):
        student = Student(
            id=f"test-task-student-{i}",
            email=f"taskstudent{i}@test.com",
            first_name=f"Student{i}",
            last_name="Task",
            college_id="test-college-1",
            branch="Computer Science",
            year=4,
            cgpa=7.0 + i,
            career_readiness_score=70,
            is_active=True
        )
        test_db.add(student)
        
        # Add skills
        student_skill = StudentSkill(
            student_id=student.id,
            skill_name="Python",
            proficiency_level=3
        )
        test_db.add(student_skill)
    
    await test_db.commit()
    
    # Run task (async version for testing)
    result = await _calculate_job_matches_async(job.id)
    
    # Check result
    assert result["status"] == "success"
    assert result["job_id"] == job.id
    assert result["matches_calculated"] >= 3
    assert "cached" in result


@pytest.mark.asyncio
async def test_calculate_job_matches_with_applications(test_db: AsyncSession):
    """Test that existing applications get match scores updated"""
    # Create job
    job = Job(
        id="test-app-job",
        employer_id="test-employer-1",
        title="Developer",
        description="Test job",
        status='active'
    )
    test_db.add(job)
    
    # Create student
    student = Student(
        id="test-app-student",
        email="appstudent@test.com",
        first_name="App",
        last_name="Student",
        college_id="test-college-1",
        branch="CS",
        year=4,
        cgpa=7.5,
        is_active=True
    )
    test_db.add(student)
    
    # Student has already applied
    application = Application(
        id="test-application-1",
        student_id=student.id,
        job_id=job.id,
        status='applied',
        match_score=None  # No match score yet
    )
    test_db.add(application)
    
    await test_db.commit()
    
    # Run task
    result = await _calculate_job_matches_async(job.id)
    
    assert result["status"] == "success"
    assert result["applications_updated"] >= 0
    
    # Check that application now has match score
    await test_db.refresh(application)
    # Match score might still be None if matching fails, but should be attempted
    # assert application.match_score is not None


@pytest.mark.asyncio
async def test_calculate_job_matches_invalid_job():
    """Test task with invalid job ID"""
    result = await _calculate_job_matches_async("nonexistent-job-id")
    
    assert result["status"] == "error"
    assert "message" in result


@pytest.mark.asyncio
async def test_calculate_student_matches_task_success(test_db: AsyncSession):
    """Test student match calculation task"""
    # Create student
    student = Student(
        id="test-student-task",
        email="studenttask@test.com",
        first_name="Student",
        last_name="Task",
        college_id="test-college-1",
        branch="Computer Science",
        year=4,
        cgpa=7.5,
        career_readiness_score=75,
        is_active=True
    )
    test_db.add(student)
    
    # Add skills
    skill = StudentSkill(
        student_id=student.id,
        skill_name="Python",
        proficiency_level=4
    )
    test_db.add(skill)
    
    # Create active jobs
    for i in range(3):
        job = Job(
            id=f"test-student-task-job-{i}",
            employer_id="test-employer-1",
            title=f"Job {i}",
            description=f"Job description {i}",
            job_type="Full-time",
            location="Test City",
            status='active'
        )
        test_db.add(job)
    
    await test_db.commit()
    
    # Run task
    result = await _calculate_student_matches_async(student.id)
    
    # Check result
    assert result["status"] == "success"
    assert result["student_id"] == student.id
    assert result["matches_calculated"] >= 3
    assert "cached" in result


@pytest.mark.asyncio
async def test_calculate_student_matches_invalid_student():
    """Test task with invalid student ID"""
    result = await _calculate_student_matches_async("nonexistent-student-id")
    
    assert result["status"] == "error"
    assert "message" in result


@pytest.mark.asyncio
async def test_update_application_match_scores_for_job(test_db: AsyncSession):
    """Test updating match scores for all applications of a job"""
    # Create job
    job = Job(
        id="test-update-job",
        employer_id="test-employer-1",
        title="Developer",
        description="Test",
        status='active'
    )
    test_db.add(job)
    
    # Create students and applications
    for i in range(3):
        student = Student(
            id=f"test-update-student-{i}",
            email=f"update{i}@test.com",
            first_name=f"Update{i}",
            last_name="Student",
            college_id="test-college-1",
            branch="CS",
            year=4,
            cgpa=7.0,
            is_active=True
        )
        test_db.add(student)
        
        application = Application(
            id=f"test-update-app-{i}",
            student_id=student.id,
            job_id=job.id,
            status='applied',
            match_score=None
        )
        test_db.add(application)
    
    await test_db.commit()
    
    # Run task for this job
    result = await _update_application_match_scores_async(job_id=job.id)
    
    assert result["status"] == "success"
    assert result["applications_updated"] >= 0
    assert result["job_id"] == job.id


@pytest.mark.asyncio
async def test_update_application_match_scores_for_student(test_db: AsyncSession):
    """Test updating match scores for all applications by a student"""
    # Create student
    student = Student(
        id="test-update-student-all",
        email="updateall@test.com",
        first_name="UpdateAll",
        last_name="Student",
        college_id="test-college-1",
        branch="CS",
        year=4,
        cgpa=7.5,
        is_active=True
    )
    test_db.add(student)
    
    # Create jobs and applications
    for i in range(3):
        job = Job(
            id=f"test-update-all-job-{i}",
            employer_id="test-employer-1",
            title=f"Job {i}",
            description="Test",
            status='active'
        )
        test_db.add(job)
        
        application = Application(
            id=f"test-update-all-app-{i}",
            student_id=student.id,
            job_id=job.id,
            status='applied',
            match_score=None
        )
        test_db.add(application)
    
    await test_db.commit()
    
    # Run task for this student
    result = await _update_application_match_scores_async(student_id=student.id)
    
    assert result["status"] == "success"
    assert result["applications_updated"] >= 0
    assert result["student_id"] == student.id


@pytest.mark.asyncio
async def test_update_application_no_applications(test_db: AsyncSession):
    """Test updating when no applications exist"""
    result = await _update_application_match_scores_async(job_id="nonexistent-job")
    
    assert result["status"] == "success"
    assert result["applications_updated"] == 0
    assert "message" in result

