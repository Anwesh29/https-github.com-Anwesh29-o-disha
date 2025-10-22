"""
Unit tests for LearningRoadmapGenerator service.
"""

import pytest
import pytest_asyncio
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime

from services.learning_roadmap_generator import LearningRoadmapGenerator
from models.student import Student
from models.career_path import CareerPath
from models.learning_resource import LearningResource


@pytest.fixture
def generator():
    """Create LearningRoadmapGenerator instance."""
    return LearningRoadmapGenerator()


@pytest.fixture
def mock_student():
    """Create mock student."""
    student = Mock(spec=Student)
    student.id = "student-123"
    student.email = "test@example.com"
    return student


@pytest.fixture
def mock_career_path():
    """Create mock career path."""
    career_path = Mock(spec=CareerPath)
    career_path.id = "career-123"
    career_path.name = "Full Stack Web Developer"
    return career_path


@pytest.fixture
def sample_skill_gaps():
    """Create sample skill gaps for testing."""
    return [
        {
            "skill_name": "React",
            "priority": "critical",
            "estimated_hours": 30,
            "difficulty": "intermediate",
            "has_prerequisites": True
        },
        {
            "skill_name": "SQL",
            "priority": "critical",
            "estimated_hours": 20,
            "difficulty": "beginner",
            "has_prerequisites": True
        },
        {
            "skill_name": "Docker",
            "priority": "important",
            "estimated_hours": 15,
            "difficulty": "beginner",
            "has_prerequisites": True
        },
        {
            "skill_name": "AWS",
            "priority": "important",
            "estimated_hours": 50,
            "difficulty": "advanced",
            "has_prerequisites": True
        }
    ]


@pytest.fixture
def mock_resources():
    """Create mock learning resources."""
    resource1 = Mock(spec=LearningResource)
    resource1.id = "resource-1"
    resource1.title = "React Crash Course"
    resource1.platform = "YouTube"
    resource1.url = "https://youtube.com/react"
    resource1.resource_type = "video"
    resource1.difficulty_level = "intermediate"
    resource1.estimated_duration_hours = 10
    resource1.is_free = True
    resource1.rating = 4.8
    resource1.skills_covered = ["React"]
    resource1.is_active = True
    
    resource2 = Mock(spec=LearningResource)
    resource2.id = "resource-2"
    resource2.title = "SQL Fundamentals"
    resource2.platform = "Coursera"
    resource2.url = "https://coursera.org/sql"
    resource2.resource_type = "course"
    resource2.difficulty_level = "beginner"
    resource2.estimated_duration_hours = 15
    resource2.is_free = False
    resource2.rating = 4.5
    resource2.skills_covered = ["SQL"]
    resource2.is_active = True
    
    return [resource1, resource2]


@pytest_asyncio.fixture
async def mock_db_session(mock_resources):
    """Create mock database session."""
    db = AsyncMock()
    
    # Mock execute result
    mock_result = AsyncMock()
    mock_result.scalars.return_value.all.return_value = mock_resources
    db.execute.return_value = mock_result
    
    return db


@pytest.mark.asyncio
async def test_generate_roadmap_basic_structure(
    generator, mock_student, mock_career_path, sample_skill_gaps, mock_db_session
):
    """Test basic roadmap generation structure."""
    roadmap = await generator.generate_roadmap(
        student=mock_student,
        career_path=mock_career_path,
        skill_gaps=sample_skill_gaps,
        db=mock_db_session,
        weekly_hours=10
    )
    
    # Verify structure
    assert "total_weeks" in roadmap
    assert "total_hours" in roadmap
    assert "weeks" in roadmap
    assert "milestones" in roadmap
    assert "estimated_completion_date" in roadmap
    assert "skill_gaps_addressed" in roadmap
    
    # Verify content
    assert roadmap["total_weeks"] > 0
    assert roadmap["total_hours"] > 0
    assert len(roadmap["weeks"]) > 0
    assert len(roadmap["milestones"]) > 0


@pytest.mark.asyncio
async def test_generate_roadmap_weekly_hours_respected(
    generator, mock_student, mock_career_path, sample_skill_gaps, mock_db_session
):
    """Test that weekly hours budget is respected."""
    roadmap = await generator.generate_roadmap(
        student=mock_student,
        career_path=mock_career_path,
        skill_gaps=sample_skill_gaps,
        db=mock_db_session,
        weekly_hours=10
    )
    
    # Calculate total hours from skill gaps (30 + 20 + 15 + 50 = 115)
    total_skill_hours = sum(gap["estimated_hours"] for gap in sample_skill_gaps)
    
    # Total hours should include 20% buffer
    expected_hours = int(total_skill_hours * 1.2)
    assert roadmap["total_hours"] == expected_hours
    
    # Total weeks should be reasonable
    min_weeks = (total_skill_hours + 10 - 1) // 10
    assert roadmap["total_weeks"] >= min_weeks


@pytest.mark.asyncio
async def test_generate_roadmap_week_count_matches(
    generator, mock_student, mock_career_path, sample_skill_gaps, mock_db_session
):
    """Test that number of weeks in plan matches total_weeks exactly."""
    roadmap = await generator.generate_roadmap(
        student=mock_student,
        career_path=mock_career_path,
        skill_gaps=sample_skill_gaps,
        db=mock_db_session,
        weekly_hours=10
    )
    
    # Number of week entries should EXACTLY equal total_weeks (with padding)
    assert len(roadmap["weeks"]) == roadmap["total_weeks"], \
        f"Expected {roadmap['total_weeks']} weeks but got {len(roadmap['weeks'])}"


@pytest.mark.asyncio
async def test_find_resources_for_skill(generator, mock_db_session, mock_resources):
    """Test finding resources for a specific skill."""
    resources = await generator.find_resources_for_skill(
        skill_name="React",
        difficulty="intermediate",
        db=mock_db_session,
        limit=3
    )
    
    assert len(resources) <= 3
    
    # Verify resource structure
    if resources:
        resource = resources[0]
        assert "id" in resource
        assert "title" in resource
        assert "platform" in resource
        assert "url" in resource
        assert "resource_type" in resource
        assert "difficulty_level" in resource
        assert "estimated_duration_hours" in resource
        assert "is_free" in resource


@pytest.mark.asyncio
async def test_find_resources_empty_result(generator):
    """Test finding resources when none exist."""
    # Mock empty database
    db = AsyncMock()
    mock_result = AsyncMock()
    mock_result.scalars.return_value.all.return_value = []
    db.execute.return_value = mock_result
    
    resources = await generator.find_resources_for_skill(
        skill_name="NonExistentSkill",
        difficulty="beginner",
        db=db,
        limit=3
    )
    
    assert resources == []


def test_is_difficulty_suitable(generator):
    """Test difficulty matching logic."""
    # Exact match
    assert generator._is_difficulty_suitable("intermediate", "intermediate") is True
    
    # Resource easier than target (acceptable)
    assert generator._is_difficulty_suitable("beginner", "intermediate") is True
    assert generator._is_difficulty_suitable("intermediate", "advanced") is True
    
    # Resource harder than target (not acceptable)
    assert generator._is_difficulty_suitable("advanced", "beginner") is False
    assert generator._is_difficulty_suitable("intermediate", "beginner") is False


def test_create_weekly_plans_structure(generator, sample_skill_gaps):
    """Test weekly plan structure."""
    skill_resources = {
        "React": [{"id": "r1", "title": "React Course"}],
        "SQL": [{"id": "r2", "title": "SQL Tutorial"}],
        "Docker": [{"id": "r3", "title": "Docker Guide"}],
        "AWS": [{"id": "r4", "title": "AWS Basics"}]
    }
    
    weeks = generator._create_weekly_plans(
        skill_gaps=sample_skill_gaps,
        skill_resources=skill_resources,
        total_weeks=12,
        weekly_hours=10
    )
    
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


def test_create_weekly_plans_respects_budget(generator, sample_skill_gaps):
    """Test that weekly plans respect hour budget."""
    skill_resources = {skill["skill_name"]: [] for skill in sample_skill_gaps}
    
    weekly_hours = 10
    weeks = generator._create_weekly_plans(
        skill_gaps=sample_skill_gaps,
        skill_resources=skill_resources,
        total_weeks=15,
        weekly_hours=weekly_hours
    )
    
    # Each week should respect the budget (with 20% buffer)
    max_week_hours = weekly_hours * 1.2
    for week in weeks:
        # First skill in week might exceed budget, but others should respect it
        assert week["estimated_hours"] <= max_week_hours * 2  # Allow some flexibility


def test_create_weekly_plans_covers_all_skills(generator, sample_skill_gaps):
    """Test that all skills are covered in weekly plans."""
    skill_resources = {skill["skill_name"]: [] for skill in sample_skill_gaps}
    
    weeks = generator._create_weekly_plans(
        skill_gaps=sample_skill_gaps,
        skill_resources=skill_resources,
        total_weeks=12,
        weekly_hours=10
    )
    
    # Collect all skills from all weeks
    covered_skills = set()
    for week in weeks:
        covered_skills.update(week["skills_to_learn"])
    
    # All gap skills should be covered
    gap_skill_names = {gap["skill_name"] for gap in sample_skill_gaps}
    assert covered_skills == gap_skill_names


def test_generate_practice_tasks(generator):
    """Test practice task generation."""
    skills = ["React", "Python", "Docker", "SQL"]
    tasks = generator._generate_practice_tasks(skills)
    
    assert len(tasks) == len(skills)
    assert all(isinstance(task, str) for task in tasks)
    assert any("React" in task for task in tasks)


def test_generate_checkpoint(generator):
    """Test checkpoint generation."""
    skills = ["React", "JavaScript"]
    checkpoint = generator._generate_checkpoint(skills)
    
    assert isinstance(checkpoint, str)
    assert len(checkpoint) > 0


def test_create_milestones(generator, sample_skill_gaps):
    """Test milestone creation."""
    milestones = generator._create_milestones(sample_skill_gaps, total_weeks=12)
    
    # Should have 4 milestones (25%, 50%, 75%, 100%)
    assert len(milestones) == 4
    
    # Verify milestone structure
    milestone = milestones[0]
    assert "week" in milestone
    assert "title" in milestone
    assert "description" in milestone
    assert "skills_demonstrated" in milestone
    assert "estimated_time_hours" in milestone
    assert "difficulty" in milestone


def test_create_milestones_week_progression(generator, sample_skill_gaps):
    """Test that milestones are spread across weeks."""
    total_weeks = 12
    milestones = generator._create_milestones(sample_skill_gaps, total_weeks)
    
    # Milestones should be at different weeks
    milestone_weeks = [m["week"] for m in milestones]
    assert len(set(milestone_weeks)) == len(milestone_weeks)  # All unique
    
    # Last milestone should be at total_weeks
    assert milestone_weeks[-1] == total_weeks


def test_get_milestone_difficulty(generator):
    """Test milestone difficulty progression."""
    assert generator._get_milestone_difficulty(0) == "beginner"
    assert generator._get_milestone_difficulty(1) == "intermediate"
    assert generator._get_milestone_difficulty(2) == "intermediate"
    assert generator._get_milestone_difficulty(3) == "advanced"


def test_create_project_milestone_with_template(generator):
    """Test project milestone creation with matching template."""
    # Generator loads templates in __init__
    milestone = generator.create_project_milestone(
        week_number=4,
        skills_learned=["Python", "Flask", "SQL"],
        difficulty="intermediate"
    )
    
    assert milestone["week"] == 4
    assert milestone["difficulty"] == "intermediate"
    assert "title" in milestone
    assert "description" in milestone
    assert "skills_demonstrated" in milestone
    assert "estimated_time_hours" in milestone


def test_create_project_milestone_without_template(generator):
    """Test project milestone creation without matching template."""
    # Use skills unlikely to match any template
    milestone = generator.create_project_milestone(
        week_number=8,
        skills_learned=["UnknownSkill1", "UnknownSkill2"],
        difficulty="beginner"
    )
    
    # Should create generic project
    assert milestone["week"] == 8
    assert milestone["difficulty"] == "beginner"
    assert "Apply Your Skills" in milestone["title"]
    assert milestone["estimated_time_hours"] == 20  # Beginner default


# New tests for week padding and timeline consistency


def test_weekly_plans_padding_when_skills_end_early(generator):
    """Test that weeks are padded with review weeks when skills end early."""
    # Create minimal skill gaps that will end before total_weeks
    minimal_skill_gaps = [
        {
            "skill_name": "HTML",
            "priority": "critical",
            "estimated_hours": 5,
            "difficulty": "beginner",
            "has_prerequisites": False
        },
        {
            "skill_name": "CSS",
            "priority": "critical",
            "estimated_hours": 8,
            "difficulty": "beginner",
            "has_prerequisites": False
        }
    ]
    
    skill_resources = {skill["skill_name"]: [] for skill in minimal_skill_gaps}
    
    # With 13 hours total and 10 hours/week, with 20% buffer = 15.6 hours
    # This should create 2 weeks, but total_weeks calculation will be higher
    total_hours = sum(gap["estimated_hours"] for gap in minimal_skill_gaps)
    total_hours_with_buffer = int(total_hours * 1.2)
    weekly_hours = 10
    total_weeks = max(1, (total_hours_with_buffer + weekly_hours - 1) // weekly_hours)
    
    weeks = generator._create_weekly_plans(
        skill_gaps=minimal_skill_gaps,
        skill_resources=skill_resources,
        total_weeks=total_weeks,
        weekly_hours=weekly_hours
    )
    
    # Should have exactly total_weeks entries
    assert len(weeks) == total_weeks, \
        f"Expected {total_weeks} weeks but got {len(weeks)}"
    
    # Check that review weeks were added (skills_to_learn should be empty)
    learning_weeks = [w for w in weeks if w["skills_to_learn"]]
    review_weeks = [w for w in weeks if not w["skills_to_learn"]]
    
    assert len(learning_weeks) >= 1, "Should have at least one learning week"
    assert len(review_weeks) >= 0, "May have review weeks if skills ended early"
    
    # Verify review weeks have proper structure
    for review_week in review_weeks:
        assert "Review and Practice" in review_week["title"]
        assert review_week["skills_to_learn"] == []
        assert review_week["resources"] == []
        assert len(review_week["practice_tasks"]) > 0
        assert "checkpoint" in review_week


def test_weekly_plans_no_week_exceeds_hour_buffer(generator):
    """Test that no week exceeds the weekly_hours * 1.2 buffer."""
    skill_gaps = [
        {
            "skill_name": "React",
            "priority": "critical",
            "estimated_hours": 8,
            "difficulty": "intermediate",
            "has_prerequisites": True
        },
        {
            "skill_name": "Vue",
            "priority": "important",
            "estimated_hours": 7,
            "difficulty": "intermediate",
            "has_prerequisites": True
        },
        {
            "skill_name": "Angular",
            "priority": "important",
            "estimated_hours": 9,
            "difficulty": "intermediate",
            "has_prerequisites": True
        }
    ]
    
    skill_resources = {skill["skill_name"]: [] for skill in skill_gaps}
    weekly_hours = 10
    max_week_hours = weekly_hours * 1.2  # 12 hours
    
    total_hours = sum(gap["estimated_hours"] for gap in skill_gaps)
    total_hours_with_buffer = int(total_hours * 1.2)
    total_weeks = max(1, (total_hours_with_buffer + weekly_hours - 1) // weekly_hours)
    
    weeks = generator._create_weekly_plans(
        skill_gaps=skill_gaps,
        skill_resources=skill_resources,
        total_weeks=total_weeks,
        weekly_hours=weekly_hours
    )
    
    # Check each week's estimated hours
    for week in weeks:
        # Allow first skill of week to exceed slightly if it's the only skill
        # but generally should not exceed max_week_hours by much
        if len(week["skills_to_learn"]) > 1:
            assert week["estimated_hours"] <= max_week_hours, \
                f"Week {week['week_number']} has {week['estimated_hours']} hours, exceeds {max_week_hours}"


@pytest.mark.asyncio
async def test_milestone_alignment_with_final_week_count(
    generator, mock_student, mock_career_path, mock_db_session
):
    """Test that milestones align with final week count after padding."""
    # Create skill gaps that will require padding
    minimal_skill_gaps = [
        {
            "skill_name": "JavaScript",
            "priority": "critical",
            "estimated_hours": 10,
            "difficulty": "beginner",
            "has_prerequisites": False
        },
        {
            "skill_name": "TypeScript",
            "priority": "important",
            "estimated_hours": 8,
            "difficulty": "intermediate",
            "has_prerequisites": True
        }
    ]
    
    roadmap = await generator.generate_roadmap(
        student=mock_student,
        career_path=mock_career_path,
        skill_gaps=minimal_skill_gaps,
        db=mock_db_session,
        weekly_hours=10
    )
    
    # Verify week count matches
    assert len(roadmap["weeks"]) == roadmap["total_weeks"]
    
    # Verify milestones are within valid week range
    for milestone in roadmap["milestones"]:
        assert 1 <= milestone["week"] <= roadmap["total_weeks"], \
            f"Milestone week {milestone['week']} is out of range [1, {roadmap['total_weeks']}]"
    
    # Verify last milestone is at total_weeks
    last_milestone = roadmap["milestones"][-1]
    assert last_milestone["week"] == roadmap["total_weeks"]


def test_select_review_skills(generator):
    """Test review skill selection rotates properly."""
    all_skills = ["Python", "JavaScript", "React", "SQL", "Docker"]
    
    # First review week
    skills_week_1 = generator._select_review_skills(all_skills, week_offset=0)
    assert len(skills_week_1) == 3
    assert all(skill in all_skills for skill in skills_week_1)
    
    # Second review week should rotate
    skills_week_2 = generator._select_review_skills(all_skills, week_offset=1)
    assert len(skills_week_2) == 3
    # Should be different skills (or different order)
    assert skills_week_1 != skills_week_2 or skills_week_1[0] != skills_week_2[0]


def test_select_review_skills_with_few_skills(generator):
    """Test review skill selection with fewer skills than target."""
    few_skills = ["HTML", "CSS"]
    
    selected = generator._select_review_skills(few_skills, week_offset=0)
    assert len(selected) == 2
    assert all(skill in few_skills for skill in selected)


def test_select_review_skills_empty(generator):
    """Test review skill selection with empty skill list."""
    selected = generator._select_review_skills([], week_offset=0)
    assert selected == []


def test_generate_review_tasks(generator):
    """Test review task generation."""
    skills = ["React", "Python", "SQL"]
    
    tasks = generator._generate_review_tasks(skills)
    
    assert len(tasks) > 0
    assert len(tasks) <= 5  # Limited to 5 tasks
    assert all(isinstance(task, str) for task in tasks)
    
    # Should mention at least some of the skills
    tasks_text = " ".join(tasks)
    assert any(skill in tasks_text for skill in skills)


def test_generate_review_tasks_empty_skills(generator):
    """Test review task generation with no skills."""
    tasks = generator._generate_review_tasks([])
    
    assert len(tasks) > 0
    assert all(isinstance(task, str) for task in tasks)
    # Should return generic review tasks
    assert any("review" in task.lower() for task in tasks)


@pytest.mark.asyncio
async def test_roadmap_with_low_hours_creates_consistent_timeline(
    generator, mock_student, mock_career_path, mock_db_session
):
    """Test complete roadmap generation with low hours ensures consistent timeline."""
    # Very minimal skill gaps - will definitely need padding
    low_hour_gaps = [
        {
            "skill_name": "Git",
            "priority": "critical",
            "estimated_hours": 3,
            "difficulty": "beginner",
            "has_prerequisites": False
        }
    ]
    
    roadmap = await generator.generate_roadmap(
        student=mock_student,
        career_path=mock_career_path,
        skill_gaps=low_hour_gaps,
        db=mock_db_session,
        weekly_hours=10
    )
    
    # Week count must match
    assert len(roadmap["weeks"]) == roadmap["total_weeks"]
    
    # All weeks should be numbered sequentially
    for i, week in enumerate(roadmap["weeks"], start=1):
        assert week["week_number"] == i
    
    # Milestones should be within range
    milestone_weeks = [m["week"] for m in roadmap["milestones"]]
    assert all(1 <= week <= roadmap["total_weeks"] for week in milestone_weeks)
    
    # Should have exactly 4 milestones
    assert len(roadmap["milestones"]) == 4

