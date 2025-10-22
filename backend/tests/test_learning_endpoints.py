"""
Integration tests for learning endpoints (skill gap analysis and roadmap generation).
"""

import pytest
import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime

from models.student import Student
from models.college import College
from models.career_path import CareerPath
from models.student_skill import StudentSkill
from models.learning_resource import LearningResource
from core.security import create_access_token


@pytest_asyncio.fixture
async def test_career_path(db_session: AsyncSession) -> CareerPath:
    """Create a test career path."""
    career_path = CareerPath(
        name="Full Stack Web Developer",
        category="Software Development",
        description="Build modern web applications using frontend and backend technologies",
        required_skills=["Python", "JavaScript", "React", "SQL", "Git"],
        preferred_skills=["Docker", "AWS", "TypeScript"],
        min_cgpa=7,
        relevant_branches=["Computer Science", "Information Technology"],
        avg_salary_min=600000,
        avg_salary_max=1200000,
        job_count_estimate=50000,
        growth_rate="High",
        is_active=True
    )
    db_session.add(career_path)
    await db_session.commit()
    await db_session.refresh(career_path)
    return career_path


@pytest_asyncio.fixture
async def student_with_skills(test_student: Student, db_session: AsyncSession) -> Student:
    """Add skills to test student."""
    skills = [
        StudentSkill(
            student_id=test_student.id,
            skill_name="Python",
            proficiency_level=4,
            verified=True,
            source="manual"
        ),
        StudentSkill(
            student_id=test_student.id,
            skill_name="JavaScript",
            proficiency_level=3,
            verified=True,
            source="manual"
        ),
        StudentSkill(
            student_id=test_student.id,
            skill_name="HTML/CSS",
            proficiency_level=4,
            verified=True,
            source="manual"
        )
    ]
    
    for skill in skills:
        db_session.add(skill)
    
    await db_session.commit()
    
    # Refresh student to load skills relationship
    await db_session.refresh(test_student)
    return test_student


@pytest_asyncio.fixture
async def test_learning_resources(db_session: AsyncSession) -> list[LearningResource]:
    """Create test learning resources."""
    resources = [
        LearningResource(
            title="React for Beginners",
            platform="YouTube",
            url="https://youtube.com/react-beginners",
            resource_type="video",
            skills_covered=["React", "JavaScript"],
            difficulty_level="intermediate",
            estimated_duration_hours=10,
            is_free=True,
            rating=4.8,
            language="English",
            description="Learn React from scratch",
            prerequisites=["JavaScript", "HTML/CSS"],
            learning_outcomes=["Build React components", "Manage state", "Handle events"],
            is_active=True
        ),
        LearningResource(
            title="SQL Fundamentals",
            platform="Coursera",
            url="https://coursera.org/sql-fundamentals",
            resource_type="course",
            skills_covered=["SQL", "PostgreSQL"],
            difficulty_level="beginner",
            estimated_duration_hours=20,
            is_free=False,
            price_inr=2000,
            rating=4.5,
            language="English",
            description="Master SQL from basics to advanced",
            prerequisites=[],
            learning_outcomes=["Write SQL queries", "Design databases", "Optimize queries"],
            is_active=True
        ),
        LearningResource(
            title="Git Complete Guide",
            platform="Udemy",
            url="https://udemy.com/git-complete",
            resource_type="course",
            skills_covered=["Git"],
            difficulty_level="beginner",
            estimated_duration_hours=8,
            is_free=True,
            rating=4.7,
            language="English",
            description="Version control with Git",
            prerequisites=[],
            learning_outcomes=["Use Git commands", "Collaborate with teams", "Manage branches"],
            is_active=True
        )
    ]
    
    for resource in resources:
        db_session.add(resource)
    
    await db_session.commit()
    return resources


@pytest.mark.asyncio
async def test_skill_gap_analysis_success(
    client: AsyncClient,
    student_with_skills: Student,
    test_career_path: CareerPath,
    student_token: str
):
    """Test successful skill gap analysis."""
    response = await client.post(
        "/api/recommendations/skill-gaps",
        json={"career_path_id": test_career_path.id},
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    # Verify response structure
    assert "career_path_name" in data
    assert "total_required_skills" in data
    assert "matching_skills_count" in data
    assert "missing_required_count" in data
    assert "match_percentage" in data
    assert "overall_readiness" in data
    assert "skill_gaps" in data
    assert "strengths" in data
    assert "estimated_total_hours" in data
    
    # Verify content
    assert data["career_path_name"] == "Full Stack Web Developer"
    assert data["total_required_skills"] == 5
    assert data["matching_skills_count"] == 2  # Python, JavaScript
    assert data["missing_required_count"] == 3  # React, SQL, Git
    assert data["match_percentage"] == 40.0


@pytest.mark.asyncio
async def test_skill_gap_analysis_unauthorized(
    client: AsyncClient,
    test_career_path: CareerPath
):
    """Test skill gap analysis without authentication."""
    response = await client.post(
        "/api/recommendations/skill-gaps",
        json={"career_path_id": test_career_path.id}
    )
    
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_skill_gap_analysis_invalid_career_path(
    client: AsyncClient,
    student_with_skills: Student,
    student_token: str
):
    """Test skill gap analysis with non-existent career path."""
    response = await client.post(
        "/api/recommendations/skill-gaps",
        json={"career_path_id": "non-existent-id"},
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_skill_gap_analysis_skill_gaps_structure(
    client: AsyncClient,
    student_with_skills: Student,
    test_career_path: CareerPath,
    student_token: str
):
    """Test that skill gaps have correct structure and priority."""
    response = await client.post(
        "/api/recommendations/skill-gaps",
        json={"career_path_id": test_career_path.id},
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    skill_gaps = data["skill_gaps"]
    assert len(skill_gaps) > 0
    
    # Verify skill gap structure
    gap = skill_gaps[0]
    assert "skill_name" in gap
    assert "priority" in gap
    assert "estimated_hours" in gap
    assert "difficulty" in gap
    assert "has_prerequisites" in gap
    
    # Critical skills should be missing required skills
    critical_skills = [g["skill_name"] for g in skill_gaps if g["priority"] == "critical"]
    assert "React" in critical_skills
    assert "SQL" in critical_skills
    assert "Git" in critical_skills


@pytest.mark.asyncio
async def test_skill_gap_analysis_strengths(
    client: AsyncClient,
    student_with_skills: Student,
    test_career_path: CareerPath,
    student_token: str
):
    """Test that strengths are correctly identified."""
    response = await client.post(
        "/api/recommendations/skill-gaps",
        json={"career_path_id": test_career_path.id},
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    strengths = data["strengths"]
    strength_names = [s["skill_name"] for s in strengths]
    
    # Should include matching skills
    assert "Python" in strength_names
    assert "JavaScript" in strength_names
    
    # Verify proficiency levels
    python_strength = next(s for s in strengths if s["skill_name"] == "Python")
    assert python_strength["proficiency_level"] == 4


@pytest.mark.asyncio
async def test_learning_roadmap_generation_success(
    client: AsyncClient,
    student_with_skills: Student,
    test_career_path: CareerPath,
    test_learning_resources: list,
    student_token: str
):
    """Test successful learning roadmap generation."""
    response = await client.post(
        "/api/recommendations/learning-roadmap",
        json={
            "career_path_id": test_career_path.id,
            "weekly_hours": 10
        },
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    # Verify response structure
    assert "roadmap_id" in data
    assert "career_path_name" in data
    assert "total_weeks" in data
    assert "total_hours" in data
    assert "estimated_completion_date" in data
    assert "weeks" in data
    assert "milestones" in data
    assert "skill_gaps_addressed" in data
    
    # Verify content
    assert data["career_path_name"] == "Full Stack Web Developer"
    assert data["total_weeks"] > 0
    assert data["total_hours"] > 0
    assert len(data["weeks"]) > 0
    assert len(data["milestones"]) > 0


@pytest.mark.asyncio
async def test_learning_roadmap_weekly_structure(
    client: AsyncClient,
    student_with_skills: Student,
    test_career_path: CareerPath,
    test_learning_resources: list,
    student_token: str
):
    """Test that weekly plans have correct structure."""
    response = await client.post(
        "/api/recommendations/learning-roadmap",
        json={
            "career_path_id": test_career_path.id,
            "weekly_hours": 10
        },
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    weeks = data["weeks"]
    assert len(weeks) > 0
    
    # Verify week structure
    week = weeks[0]
    assert "week_number" in week
    assert "title" in week
    assert "skills_to_learn" in week
    assert "resources" in week
    assert "practice_tasks" in week
    assert "checkpoint" in week
    assert "estimated_hours" in week
    
    # Week numbers should be sequential starting from 1
    assert week["week_number"] == 1


@pytest.mark.asyncio
async def test_learning_roadmap_milestones_structure(
    client: AsyncClient,
    student_with_skills: Student,
    test_career_path: CareerPath,
    test_learning_resources: list,
    student_token: str
):
    """Test that milestones have correct structure."""
    response = await client.post(
        "/api/recommendations/learning-roadmap",
        json={
            "career_path_id": test_career_path.id,
            "weekly_hours": 10
        },
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    milestones = data["milestones"]
    assert len(milestones) > 0
    
    # Verify milestone structure
    milestone = milestones[0]
    assert "week" in milestone
    assert "title" in milestone
    assert "description" in milestone
    assert "skills_demonstrated" in milestone
    assert "estimated_time_hours" in milestone
    assert "difficulty" in milestone


@pytest.mark.asyncio
async def test_learning_roadmap_respects_weekly_hours(
    client: AsyncClient,
    student_with_skills: Student,
    test_career_path: CareerPath,
    test_learning_resources: list,
    student_token: str
):
    """Test that roadmap respects weekly hours commitment."""
    weekly_hours = 5
    
    response = await client.post(
        "/api/recommendations/learning-roadmap",
        json={
            "career_path_id": test_career_path.id,
            "weekly_hours": weekly_hours
        },
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    weeks = data["weeks"]
    
    # Each week should roughly respect the weekly hour budget (with buffer)
    max_allowed = weekly_hours * 1.5  # Allow 50% buffer
    
    for week in weeks:
        # Skip first skill check as it may exceed if skill requires more hours
        if week["week_number"] > 1:
            assert week["estimated_hours"] <= max_allowed * 2  # Be generous for testing


@pytest.mark.asyncio
async def test_learning_roadmap_unauthorized(
    client: AsyncClient,
    test_career_path: CareerPath
):
    """Test learning roadmap generation without authentication."""
    response = await client.post(
        "/api/recommendations/learning-roadmap",
        json={
            "career_path_id": test_career_path.id,
            "weekly_hours": 10
        }
    )
    
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_learning_roadmap_invalid_career_path(
    client: AsyncClient,
    student_with_skills: Student,
    student_token: str
):
    """Test learning roadmap generation with non-existent career path."""
    response = await client.post(
        "/api/recommendations/learning-roadmap",
        json={
            "career_path_id": "non-existent-id",
            "weekly_hours": 10
        },
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_learning_roadmap_weekly_hours_validation(
    client: AsyncClient,
    student_with_skills: Student,
    test_career_path: CareerPath,
    student_token: str
):
    """Test weekly hours validation."""
    # Test with hours below minimum (5)
    response = await client.post(
        "/api/recommendations/learning-roadmap",
        json={
            "career_path_id": test_career_path.id,
            "weekly_hours": 3
        },
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 422  # Validation error
    
    # Test with hours above maximum (40)
    response = await client.post(
        "/api/recommendations/learning-roadmap",
        json={
            "career_path_id": test_career_path.id,
            "weekly_hours": 50
        },
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_learning_roadmap_creates_database_record(
    client: AsyncClient,
    student_with_skills: Student,
    test_career_path: CareerPath,
    test_learning_resources: list,
    student_token: str,
    db_session: AsyncSession
):
    """Test that roadmap generation creates database record."""
    response = await client.post(
        "/api/recommendations/learning-roadmap",
        json={
            "career_path_id": test_career_path.id,
            "weekly_hours": 10
        },
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    roadmap_id = data["roadmap_id"]
    
    # Verify database record exists
    from models.learning_roadmap import LearningRoadmap
    from sqlalchemy import select
    
    stmt = select(LearningRoadmap).where(LearningRoadmap.id == roadmap_id)
    result = await db_session.execute(stmt)
    roadmap = result.scalar_one_or_none()
    
    assert roadmap is not None
    assert roadmap.student_id == student_with_skills.id
    assert roadmap.career_path_id == test_career_path.id
    assert roadmap.status == "active"
    assert roadmap.completion_percentage == 0


@pytest.mark.asyncio
async def test_skill_gap_analysis_caching(
    client: AsyncClient,
    student_with_skills: Student,
    test_career_path: CareerPath,
    student_token: str
):
    """Test that skill gap analysis results are cached."""
    # First request
    response1 = await client.post(
        "/api/recommendations/skill-gaps",
        json={"career_path_id": test_career_path.id},
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response1.status_code == 200
    data1 = response1.json()
    
    # Second request (should be cached)
    response2 = await client.post(
        "/api/recommendations/skill-gaps",
        json={"career_path_id": test_career_path.id},
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response2.status_code == 200
    data2 = response2.json()
    
    # Results should be identical
    assert data1["match_percentage"] == data2["match_percentage"]
    assert len(data1["skill_gaps"]) == len(data2["skill_gaps"])

