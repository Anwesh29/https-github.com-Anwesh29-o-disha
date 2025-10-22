"""
Tests for project suggestion and collaboration API endpoints.
Follows the pattern from test_recommendation_endpoints.py and test_learning_endpoints.py.
"""

import pytest
import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from models.student import Student
from models.project_template import ProjectTemplate
from models.project import Project
import uuid


@pytest.mark.asyncio
async def test_get_suggestions_success(client: AsyncClient, student_token: str, sample_templates, db_session: AsyncSession):
    """Test POST /api/projects/suggestions endpoint."""
    # Make request
    response = await client.post(
        "/api/projects/suggestions",
        json={
            "target_role": "Full Stack Developer",
            "count": 5
        },
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    # Assertions
    assert response.status_code == 200
    data = response.json()
    assert "suggestions" in data
    assert isinstance(data["suggestions"], list)
    assert len(data["suggestions"]) <= 5
    
    # Check suggestion structure
    if len(data["suggestions"]) > 0:
        suggestion = data["suggestions"][0]
        assert "title" in suggestion
        assert "difficulty" in suggestion
        assert "skills_learned" in suggestion
        assert "why_recommended" in suggestion
        assert "match_score" in suggestion


@pytest.mark.asyncio
async def test_get_templates_with_filters(client: AsyncClient, student_token: str, sample_templates, db_session: AsyncSession):
    """Test GET /api/projects/templates with filters."""
    # Make request with filters
    response = await client.get(
        "/api/projects/templates?domain=web_development&difficulty=intermediate",
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    # Assertions
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    
    # Verify filters applied
    for template in data:
        assert template["domain"] == "web_development"
        assert template["difficulty"] == "intermediate"


@pytest.mark.asyncio
async def test_get_templates_case_insensitive_skills_filter(client: AsyncClient, student_token: str, db_session: AsyncSession):
    """
    Test GET /api/projects/templates with case-insensitive skills filtering.
    
    This test validates that the skills filter correctly performs case-insensitive matching
    against JSONB arrays using jsonb_array_elements_text with proper alias references.
    """
    # Create test templates with various skill casings
    template1 = ProjectTemplate(
        id=str(uuid.uuid4()),
        title="React E-commerce Site",
        description="Build an e-commerce platform",
        domain="web_development",
        difficulty="intermediate",
        skills_required=["react", "node.js", "mongodb"],  # lowercase
        skills_learned=["api integration", "payment processing"],
        estimated_hours=40,
        is_active=True,
        usage_count=10
    )
    
    template2 = ProjectTemplate(
        id=str(uuid.uuid4()),
        title="Full Stack Dashboard",
        description="Analytics dashboard",
        domain="web_development",
        difficulty="intermediate",
        skills_required=["React", "Node.js", "PostgreSQL"],  # Mixed case
        skills_learned=["Data Visualization", "REST APIs"],
        estimated_hours=35,
        is_active=True,
        usage_count=8
    )
    
    template3 = ProjectTemplate(
        id=str(uuid.uuid4()),
        title="Mobile App Backend",
        description="Backend for mobile app",
        domain="backend",
        difficulty="intermediate",
        skills_required=["Python", "FastAPI", "Docker"],  # Different stack
        skills_learned=["containerization", "API design"],
        estimated_hours=30,
        is_active=True,
        usage_count=5
    )
    
    db_session.add_all([template1, template2, template3])
    await db_session.commit()
    
    # Test 1: Query with mixed-case skills "React" and "node.js"
    response = await client.get(
        "/api/projects/templates?skills=React&skills=node.js",
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 2, "Should return at least templates 1 and 2"
    
    # Verify both template1 and template2 are in results (case-insensitive match)
    titles = [t["title"] for t in data]
    assert "React E-commerce Site" in titles, "Should match lowercase 'react'"
    assert "Full Stack Dashboard" in titles, "Should match capitalized 'React'"
    assert "Mobile App Backend" not in titles, "Should not match unrelated template"
    
    # Test 2: Query with all uppercase skill
    response2 = await client.get(
        "/api/projects/templates?skills=REACT",
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response2.status_code == 200
    data2 = response2.json()
    assert len(data2) >= 2, "Should return both React templates regardless of case"
    titles2 = [t["title"] for t in data2]
    assert "React E-commerce Site" in titles2
    assert "Full Stack Dashboard" in titles2
    
    # Test 3: Skills learned should also be matched
    response3 = await client.get(
        "/api/projects/templates?skills=api+integration",
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response3.status_code == 200
    data3 = response3.json()
    titles3 = [t["title"] for t in data3]
    assert "React E-commerce Site" in titles3, "Should match skills_learned case-insensitively"


@pytest.mark.asyncio
async def test_find_collaborators(client: AsyncClient, student_token: str, test_student: Student, db_session: AsyncSession):
    """Test POST /api/projects/collaborate endpoint."""
    # Create a test project
    project = Project(
        id=str(uuid.uuid4()),
        student_id=test_student.id,
        title="Test Project",
        description="Test Description",
        tech_stack=["React", "Node.js"],
        collaboration_enabled=True
    )
    db_session.add(project)
    await db_session.commit()
    
    # Make request
    response = await client.post(
        "/api/projects/collaborate",
        json={
            "project_id": project.id,
            "collaboration_type": "team_member",
            "top_k": 5
        },
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    # Assertions
    assert response.status_code == 200
    data = response.json()
    assert "matches" in data
    assert "project_title" in data
    assert data["project_title"] == "Test Project"


@pytest.mark.asyncio
async def test_github_sync_success(client: AsyncClient, student_token: str, test_student: Student, db_session: AsyncSession, monkeypatch):
    """Test POST /api/students/me/github/sync endpoint."""
    # Set GitHub URL for test student
    test_student.github_url = "https://github.com/testuser"
    await db_session.commit()
    
    # Mock GitHub service (simplified for test)
    async def mock_sync(*args, **kwargs):
        return {
            'projects_synced': 3,
            'projects_created': 2,
            'projects_updated': 1,
            'errors': []
        }
    
    # Mock the service method
    from services.github_integration_service import GitHubIntegrationService
    monkeypatch.setattr(GitHubIntegrationService, 'sync_student_github_projects', mock_sync)
    
    # Make request
    response = await client.post(
        "/api/students/me/github/sync",
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    # Assertions
    assert response.status_code == 200
    data = response.json()
    assert data["projects_synced"] == 3
    assert data["projects_created"] == 2
    assert data["projects_updated"] == 1


@pytest.mark.asyncio
async def test_github_sync_no_url(client: AsyncClient, student_token: str):
    """Test GitHub sync fails without GitHub URL."""
    response = await client.post(
        "/api/students/me/github/sync",
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    # Should return 400 error
    assert response.status_code == 400
    assert "GitHub URL not set" in response.json()["detail"]


@pytest.mark.asyncio
async def test_duplicate_collaboration_request_prevention(client: AsyncClient, student_token: str, test_student: Student, db_session: AsyncSession):
    """
    Test that duplicate collaboration requests return 409 and only one row exists in DB.
    
    This test validates both:
    1. Application-level duplicate check (pre-insert query)
    2. Database-level unique constraint enforcement (uq_proj_collab_project_student)
    
    The unique constraint on (project_id, student_id) prevents duplicates regardless of
    collaboration_type or status, enforcing uniqueness at the database level to handle
    race conditions that could bypass application-level checks.
    """
    # Create a test project owned by test_student
    project = Project(
        id=str(uuid.uuid4()),
        student_id=test_student.id,
        title="Test Collaboration Project",
        description="Test Description",
        tech_stack=["Python", "FastAPI"],
        collaboration_enabled=True
    )
    db_session.add(project)
    await db_session.commit()
    
    # Create a target student (collaborator)
    from models.college import College
    from sqlalchemy import select
    
    # Get or create college
    college_query = select(College).limit(1)
    result = await db_session.execute(college_query)
    college = result.scalar_one_or_none()
    
    if not college:
        college = College(
            id=str(uuid.uuid4()),
            name="Test College",
            location="Test Location",
            type="Engineering"
        )
        db_session.add(college)
        await db_session.commit()
    
    target_student = Student(
        id=str(uuid.uuid4()),
        email="collaborator@test.com",
        password_hash="hashedpass",
        first_name="Collab",
        last_name="Student",
        college_id=college.id,
        branch="Computer Science",
        year=2
    )
    db_session.add(target_student)
    await db_session.commit()
    
    # First collaboration request - should succeed
    response1 = await client.post(
        f"/api/projects/{project.id}/collaboration-request",
        json={
            "target_student_id": target_student.id,
            "collaboration_type": "team_member",
            "message": "Let's collaborate!"
        },
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response1.status_code == 200
    data1 = response1.json()
    assert data1["project_id"] == project.id
    assert data1["student_id"] == target_student.id
    assert data1["status"] == "pending"
    
    # Second collaboration request - should fail with 409
    # Using different collaboration_type to test that uniqueness is enforced
    # on (project_id, student_id) only, not including collaboration_type
    response2 = await client.post(
        f"/api/projects/{project.id}/collaboration-request",
        json={
            "target_student_id": target_student.id,
            "collaboration_type": "code_review",  # Different type, same student
            "message": "Another request"
        },
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response2.status_code == 409
    assert "already exists" in response2.json()["detail"].lower()
    
    # Verify only one collaboration record exists in the database
    from models.project_collaboration import ProjectCollaboration
    query = select(ProjectCollaboration).where(
        ProjectCollaboration.project_id == project.id,
        ProjectCollaboration.student_id == target_student.id
    )
    result = await db_session.execute(query)
    collaborations = result.scalars().all()
    
    assert len(collaborations) == 1, "Only one collaboration record should exist"
    assert collaborations[0].collaboration_type == "team_member", "First request should be preserved"


@pytest.mark.asyncio
async def test_database_constraint_prevents_duplicates(db_session: AsyncSession, test_student: Student):
    """
    Test that the database unique constraint on (project_id, student_id) prevents duplicates
    even when bypassing application-level checks.
    
    This test directly inserts into the database to validate that the unique constraint
    'uq_proj_collab_project_student' is enforced at the database level, which is critical
    for handling race conditions where multiple concurrent requests could bypass
    application-level duplicate checks.
    """
    from models.project_collaboration import ProjectCollaboration
    from models.college import College
    from sqlalchemy import select
    from sqlalchemy.exc import IntegrityError
    
    # Create a test project
    project = Project(
        id=str(uuid.uuid4()),
        student_id=test_student.id,
        title="DB Constraint Test Project",
        description="Testing DB-level uniqueness",
        tech_stack=["Python"],
        collaboration_enabled=True
    )
    db_session.add(project)
    await db_session.commit()
    
    # Get or create college for target student
    college_query = select(College).limit(1)
    result = await db_session.execute(college_query)
    college = result.scalar_one_or_none()
    
    if not college:
        college = College(
            id=str(uuid.uuid4()),
            name="Test College",
            location="Test Location",
            type="Engineering"
        )
        db_session.add(college)
        await db_session.commit()
    
    # Create target student
    target_student = Student(
        id=str(uuid.uuid4()),
        email="dbtest@example.com",
        password_hash="hashedpass",
        first_name="DB",
        last_name="Test",
        college_id=college.id,
        branch="Computer Science",
        year=2
    )
    db_session.add(target_student)
    await db_session.commit()
    
    # First direct insert - should succeed
    collab1 = ProjectCollaboration(
        project_id=project.id,
        student_id=target_student.id,
        collaboration_type="team_member",
        status="pending",
        message="First collaboration"
    )
    db_session.add(collab1)
    await db_session.commit()
    
    # Verify first insert succeeded
    query = select(ProjectCollaboration).where(
        ProjectCollaboration.project_id == project.id,
        ProjectCollaboration.student_id == target_student.id
    )
    result = await db_session.execute(query)
    collaborations = result.scalars().all()
    assert len(collaborations) == 1
    
    # Second direct insert with same (project_id, student_id) - should fail
    # Even with different collaboration_type and status
    collab2 = ProjectCollaboration(
        project_id=project.id,
        student_id=target_student.id,
        collaboration_type="code_review",  # Different type
        status="accepted",  # Different status
        message="Second collaboration attempt"
    )
    db_session.add(collab2)
    
    # Attempt to commit should raise IntegrityError due to unique constraint
    with pytest.raises(IntegrityError) as exc_info:
        await db_session.commit()
    
    # Verify the error is related to the unique constraint
    assert "uq_proj_collab_project_student" in str(exc_info.value).lower() or \
           "unique constraint" in str(exc_info.value).lower() or \
           "duplicate key" in str(exc_info.value).lower()
    
    # Rollback the failed transaction
    await db_session.rollback()
    
    # Verify still only one collaboration record exists
    result = await db_session.execute(query)
    collaborations = result.scalars().all()
    assert len(collaborations) == 1, "Database constraint should prevent duplicate insertion"
    assert collaborations[0].collaboration_type == "team_member", "Original record should be preserved"
