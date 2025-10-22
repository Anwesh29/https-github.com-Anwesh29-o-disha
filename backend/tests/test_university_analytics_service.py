"""
Tests for University Analytics Service
"""

import pytest
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession

from services.university_analytics_service import UniversityAnalyticsService
from models.student import Student
from models.placement_outcome import PlacementOutcome
from models.student_skill import StudentSkill
from models.job import Job
from models.job_skill import JobSkill
from models.college import College


@pytest.fixture
def analytics_service():
    """Fixture providing analytics service instance"""
    return UniversityAnalyticsService()


@pytest.mark.asyncio
async def test_calculate_overview_metrics(db_session: AsyncSession, test_college: College):
    """Test calculation of college-level overview metrics"""
    service = UniversityAnalyticsService()
    
    # Create test students
    for i in range(10):
        student = Student(
            email=f"student{i}@test.com",
            password_hash="hashed",
            first_name=f"Student{i}",
            last_name="Test",
            college_id=test_college.id,
            branch="CSE" if i < 5 else "ECE",
            year=4,
            cgpa=7.0 + (i % 3),
            career_readiness_score=50 + (i * 5)
        )
        db_session.add(student)
    
    await db_session.commit()
    
    # Calculate metrics
    metrics = await service.calculate_overview_metrics(test_college.id, db_session)
    
    # Assertions
    assert metrics["total_students"] == 10
    assert "placement_rate" in metrics
    assert "branch_distribution" in metrics
    assert metrics["branch_distribution"]["CSE"] == 5
    assert metrics["branch_distribution"]["ECE"] == 5
    assert "crs_distribution" in metrics


@pytest.mark.asyncio
async def test_calculate_department_metrics(db_session: AsyncSession, test_college: College):
    """Test calculation of department-specific metrics"""
    service = UniversityAnalyticsService()
    
    # Create CSE students
    for i in range(5):
        student = Student(
            email=f"cse{i}@test.com",
            password_hash="hashed",
            first_name=f"CSE{i}",
            last_name="Test",
            college_id=test_college.id,
            branch="CSE",
            year=4,
            cgpa=7.5,
            career_readiness_score=60
        )
        db_session.add(student)
        
        # Add skills
        skill = StudentSkill(
            student_id=student.id,
            skill_name="Python",
            proficiency_level=70
        )
        db_session.add(skill)
    
    await db_session.commit()
    
    # Calculate department metrics
    dept_metrics = await service.calculate_department_metrics(
        test_college.id, "CSE", db_session
    )
    
    # Assertions
    assert dept_metrics["department_name"] == "CSE"
    assert dept_metrics["total_students"] == 5
    assert "top_skills" in dept_metrics
    assert "comparison_to_college" in dept_metrics


@pytest.mark.asyncio
async def test_generate_skill_gap_heatmap(db_session: AsyncSession, test_college: College):
    """Test skill gap heatmap generation with job demand"""
    service = UniversityAnalyticsService()
    
    # Create students with skills
    student = Student(
        email="student@test.com",
        password_hash="hashed",
        first_name="Test",
        last_name="Student",
        college_id=test_college.id,
        branch="CSE",
        year=4
    )
    db_session.add(student)
    await db_session.commit()
    
    # Add skills
    skill = StudentSkill(
        student_id=student.id,
        skill_name="Python",
        proficiency_level=70
    )
    db_session.add(skill)
    
    # Create test employer
    from models.employer import Employer
    employer = Employer(
        email="employer@test.com",
        password_hash="hashed",
        company_name="Test Corp",
        industry="IT"
    )
    db_session.add(employer)
    await db_session.commit()
    
    # Create job with skill requirements
    job = Job(
        employer_id=employer.id,
        title="Python Developer",
        description="Test job",
        job_type="full_time",
        status="active"
    )
    db_session.add(job)
    await db_session.commit()
    
    job_skill = JobSkill(
        job_id=job.id,
        skill_name="Python",
        importance="required"
    )
    db_session.add(job_skill)
    await db_session.commit()
    
    # Generate heatmap
    heatmap = await service.generate_skill_gap_heatmap(test_college.id, db_session)
    
    # Assertions
    assert "departments" in heatmap
    assert "skills" in heatmap
    assert "heatmap_data" in heatmap
    assert "skill_demand" in heatmap
    assert "critical_gaps" in heatmap


@pytest.mark.asyncio
async def test_calculate_year_over_year_trends(db_session: AsyncSession, test_college: College):
    """
    Test year-over-year placement trends calculation.
    
    This test verifies the data integrity guarantee:
    - Each student has one PlacementOutcome record per year
    - Cohort size includes both placed and unplaced students
    - Placement rate is accurate (not overestimated)
    """
    service = UniversityAnalyticsService()
    
    # Create students
    students = []
    for i in range(10):
        student = Student(
            email=f"student{i}@test.com",
            password_hash="hashed",
            first_name=f"Student{i}",
            last_name="Test",
            college_id=test_college.id,
            branch="CSE",
            year=4
        )
        db_session.add(student)
        students.append(student)
    
    await db_session.commit()
    
    # Create placement outcomes for different years
    # 2023: 5 students total, 3 placed (60% placement rate)
    # 2024: 5 students total, 4 placed (80% placement rate)
    for i, student in enumerate(students):
        if i < 5:  # Year 2023
            placement = PlacementOutcome(
                student_id=student.id,
                company_name="Test Corp" if i < 3 else "N/A",
                job_title="Software Engineer" if i < 3 else "N/A",
                salary_lpa=5.0 + i if i < 3 else 0.0,
                placement_type="campus_placement" if i < 3 else "campus_placement",
                placed=True if i < 3 else False,  # 3 placed, 2 unplaced
                placement_year=2023
            )
        else:  # Year 2024
            placement = PlacementOutcome(
                student_id=student.id,
                company_name="Test Corp" if i < 9 else "N/A",
                job_title="Software Engineer" if i < 9 else "N/A",
                salary_lpa=6.0 + (i - 5) if i < 9 else 0.0,
                placement_type="campus_placement" if i < 9 else "campus_placement",
                placed=True if i < 9 else False,  # 4 placed, 1 unplaced
                placement_year=2024
            )
        db_session.add(placement)
    
    await db_session.commit()
    
    # Calculate trends
    trends = await service.calculate_year_over_year_trends(test_college.id, db_session)
    
    # Assertions
    assert "yearly_metrics" in trends
    assert "trends" in trends
    assert len(trends["yearly_metrics"]) == 2  # 2023 and 2024
    
    # Check 2023 metrics
    metrics_2023 = next(m for m in trends["yearly_metrics"] if m["year"] == 2023)
    assert metrics_2023["total_students"] == 5  # Cohort includes all students
    assert metrics_2023["total_placements"] == 3  # Only placed students
    assert metrics_2023["placement_rate"] == 60.0  # 3/5 * 100
    
    # Check 2024 metrics
    metrics_2024 = next(m for m in trends["yearly_metrics"] if m["year"] == 2024)
    assert metrics_2024["total_students"] == 5  # Cohort includes all students
    assert metrics_2024["total_placements"] == 4  # Only placed students
    assert metrics_2024["placement_rate"] == 80.0  # 4/5 * 100
    
    # Verify YoY improvement
    assert metrics_2024["change_from_previous"]["placement_rate_change"] == 20.0


@pytest.mark.asyncio
async def test_empty_data_handling(db_session: AsyncSession, test_college: College):
    """Test that service handles empty data gracefully"""
    service = UniversityAnalyticsService()
    
    # Calculate metrics with no data
    metrics = await service.calculate_overview_metrics(test_college.id, db_session)
    
    # Should return empty structure
    assert metrics["total_students"] == 0
    assert metrics["placement_rate"] == 0.0
    assert metrics["average_ctc"] == 0.0

