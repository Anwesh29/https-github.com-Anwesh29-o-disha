"""
Tests for ProjectSuggestionService.
Follows the pattern from test_skill_gap_analyzer.py and test_learning_roadmap_generator.py.
"""

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from services.project_suggestion_service import ProjectSuggestionService
from models.student import Student
from models.project_template import ProjectTemplate
import uuid


@pytest.fixture
def suggestion_service():
    """Return ProjectSuggestionService instance."""
    return ProjectSuggestionService()


@pytest_asyncio.fixture
async def sample_templates(db_session: AsyncSession):
    """Create sample project templates for testing."""
    templates = [
        ProjectTemplate(
            id=uuid.uuid4(),
            title="E-commerce Platform",
            description="Build a complete e-commerce store",
            domain="web_development",
            difficulty="intermediate",
            skills_required=["React", "Node.js", "PostgreSQL"],
            skills_learned=["REST API Design", "Payment Integration", "Database Design"],
            estimated_hours=60,
            learning_outcomes=["Master API design", "Implement payments"],
            example_features=["Product catalog", "Shopping cart"],
            tech_stack=["React", "Express", "PostgreSQL"],
            prerequisites=[],
            difficulty_level=3,
            is_active=True,
            usage_count=10
        ),
        ProjectTemplate(
            id=uuid.uuid4(),
            title="Chat Application",
            description="Real-time messaging app",
            domain="web_development",
            difficulty="intermediate",
            skills_required=["React", "Socket.io", "Node.js"],
            skills_learned=["WebSocket", "Real-time Communication"],
            estimated_hours=35,
            learning_outcomes=["Build real-time features"],
            example_features=["Chat rooms", "Private messages"],
            tech_stack=["React", "Socket.io"],
            prerequisites=[],
            difficulty_level=3,
            is_active=True,
            usage_count=15
        ),
        ProjectTemplate(
            id=uuid.uuid4(),
            title="Todo List App",
            description="Simple task manager",
            domain="web_development",
            difficulty="beginner",
            skills_required=["HTML", "CSS", "JavaScript"],
            skills_learned=["DOM Manipulation", "Local Storage"],
            estimated_hours=20,
            learning_outcomes=["Learn JavaScript basics"],
            example_features=["Add/delete tasks"],
            tech_stack=["Vanilla JavaScript"],
            prerequisites=[],
            difficulty_level=1,
            is_active=True,
            usage_count=50
        )
    ]
    
    for template in templates:
        db_session.add(template)
    
    await db_session.commit()
    return templates


@pytest.mark.asyncio
async def test_suggest_projects_success(suggestion_service, test_student, sample_templates, db_session):
    """Test successful project suggestion generation."""
    # Define skill gaps
    skill_gaps = ["React", "Node.js", "WebSocket"]
    
    # Get suggestions
    suggestions = await suggestion_service.suggest_projects(
        student=test_student,
        target_role="Full Stack Developer",
        skill_gaps=skill_gaps,
        db=db_session,
        count=3
    )
    
    # Assertions
    assert len(suggestions) > 0
    assert len(suggestions) <= 3
    assert all('title' in s for s in suggestions)
    assert all('why_recommended' in s for s in suggestions)
    assert all('match_score' in s for s in suggestions)


@pytest.mark.asyncio
async def test_map_gaps_to_templates(suggestion_service, sample_templates, db_session):
    """Test mapping skill gaps to templates."""
    skill_gaps = ["React", "Node.js"]
    
    templates = await suggestion_service.map_gaps_to_templates(
        skill_gaps=skill_gaps,
        domain="web_development",
        db=db_session
    )
    
    # Should return templates that address at least one skill gap
    assert len(templates) > 0
    for template in templates:
        assert any(gap in template.skills_learned for gap in skill_gaps)


def test_calculate_difficulty_match(suggestion_service, test_student):
    """Test difficulty matching logic."""
    # High CRS student with many projects
    test_student.career_readiness_score = 75
    existing_projects = 8
    
    # Should match well with advanced difficulty
    match_score = suggestion_service.calculate_difficulty_match(
        student=test_student,
        template_difficulty="advanced",
        existing_projects_count=existing_projects
    )
    
    assert match_score > 0.5  # Should be a good match
    
    # Low CRS student with few projects
    test_student.career_readiness_score = 30
    existing_projects = 1
    
    # Should match poorly with advanced difficulty
    match_score = suggestion_service.calculate_difficulty_match(
        student=test_student,
        template_difficulty="advanced",
        existing_projects_count=existing_projects
    )
    
    assert match_score < 0.5  # Should be a poor match


def test_estimate_completion_time(suggestion_service, test_student, sample_templates):
    """Test personalized time estimation."""
    template = sample_templates[0]  # E-commerce template (60 hours)
    
    # Student with matching skills should get reduced time
    from models.student_skill import StudentSkill
    test_student.skills = [
        StudentSkill(skill_name="React", proficiency_level=4),
        StudentSkill(skill_name="Node.js", proficiency_level=3)
    ]
    
    estimated_time = suggestion_service.estimate_completion_time(
        template=template,
        student=test_student
    )
    
    # Should be less than base time due to existing skills
    assert estimated_time < template.estimated_hours

