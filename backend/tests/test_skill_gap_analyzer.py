"""
Unit tests for SkillGapAnalyzer service.
"""

import pytest
from unittest.mock import Mock, patch
from datetime import datetime

from services.skill_gap_analyzer import SkillGapAnalyzer
from models.student import Student
from models.career_path import CareerPath
from models.student_skill import StudentSkill


@pytest.fixture
def analyzer():
    """Create SkillGapAnalyzer instance."""
    return SkillGapAnalyzer()


@pytest.fixture
def mock_student():
    """Create mock student with skills."""
    student = Mock(spec=Student)
    student.id = "student-123"
    student.email = "test@example.com"
    student.cgpa = 8.5
    
    # Mock skills
    skill1 = Mock(spec=StudentSkill)
    skill1.skill_name = "Python"
    skill1.proficiency_level = 4
    
    skill2 = Mock(spec=StudentSkill)
    skill2.skill_name = "JavaScript"
    skill2.proficiency_level = 3
    
    skill3 = Mock(spec=StudentSkill)
    skill3.skill_name = "HTML/CSS"
    skill3.proficiency_level = 4
    
    student.skills = [skill1, skill2, skill3]
    return student


@pytest.fixture
def mock_career_path():
    """Create mock career path."""
    career_path = Mock(spec=CareerPath)
    career_path.id = "career-123"
    career_path.name = "Full Stack Web Developer"
    career_path.required_skills = ["Python", "JavaScript", "React", "SQL", "Git"]
    career_path.preferred_skills = ["Docker", "AWS", "TypeScript"]
    return career_path


def test_analyze_gaps_basic(analyzer, mock_student, mock_career_path):
    """Test basic skill gap analysis."""
    result = analyzer.analyze_gaps(mock_student, mock_career_path)
    
    # Verify structure
    assert "total_required_skills" in result
    assert "matching_skills_count" in result
    assert "missing_required_count" in result
    assert "skill_gaps" in result
    assert "strengths" in result
    assert "match_percentage" in result
    assert "overall_readiness" in result
    
    # Verify counts
    assert result["total_required_skills"] == 5
    assert result["matching_skills_count"] == 2  # Python, JavaScript
    assert result["missing_required_count"] == 3  # React, SQL, Git
    assert result["missing_preferred_count"] == 3  # Docker, AWS, TypeScript


def test_analyze_gaps_match_percentage(analyzer, mock_student, mock_career_path):
    """Test match percentage calculation."""
    result = analyzer.analyze_gaps(mock_student, mock_career_path)
    
    # 2 out of 5 required skills = 40%
    assert result["match_percentage"] == 40.0


def test_analyze_gaps_skill_gaps_priority(analyzer, mock_student, mock_career_path):
    """Test that missing required skills have critical priority."""
    result = analyzer.analyze_gaps(mock_student, mock_career_path)
    
    skill_gaps = result["skill_gaps"]
    
    # Check that React, SQL, Git are in gaps with critical priority
    critical_skills = [gap["skill_name"] for gap in skill_gaps if gap["priority"] == "critical"]
    assert "React" in critical_skills
    assert "SQL" in critical_skills
    assert "Git" in critical_skills
    
    # Check that preferred skills have important priority
    important_skills = [gap["skill_name"] for gap in skill_gaps if gap["priority"] == "important"]
    assert "Docker" in important_skills
    assert "AWS" in important_skills
    assert "TypeScript" in important_skills


def test_analyze_gaps_strengths(analyzer, mock_student, mock_career_path):
    """Test strengths identification."""
    result = analyzer.analyze_gaps(mock_student, mock_career_path)
    
    strengths = result["strengths"]
    strength_names = [s["skill_name"] for s in strengths]
    
    # Should include Python and JavaScript (matching required/preferred)
    assert "Python" in strength_names
    assert "JavaScript" in strength_names
    
    # Check proficiency levels
    python_strength = next(s for s in strengths if s["skill_name"] == "Python")
    assert python_strength["proficiency_level"] == 4


def test_analyze_gaps_readiness_level(analyzer, mock_student, mock_career_path):
    """Test readiness level calculation."""
    result = analyzer.analyze_gaps(mock_student, mock_career_path)
    
    # With 40% match and 3 missing required skills, should be "significant_gaps"
    assert result["overall_readiness"] == "significant_gaps"


def test_check_prerequisites_met(analyzer):
    """Test prerequisite checking when all prerequisites are met."""
    student_skills = {"Python": 3, "JavaScript": 4, "HTML/CSS": 3}
    
    # React requires JavaScript and HTML/CSS
    has_prereqs, missing = analyzer._check_prerequisites("React", student_skills)
    
    assert has_prereqs is True
    assert len(missing) == 0


def test_check_prerequisites_missing(analyzer):
    """Test prerequisite checking when prerequisites are missing."""
    student_skills = {"Python": 3}
    
    # React requires JavaScript and HTML/CSS
    has_prereqs, missing = analyzer._check_prerequisites("React", student_skills)
    
    assert has_prereqs is False
    assert "JavaScript" in missing
    assert "HTML/CSS" in missing


def test_check_prerequisites_none_required(analyzer):
    """Test prerequisite checking for skills with no prerequisites."""
    student_skills = {}
    
    # Python has no prerequisites
    has_prereqs, missing = analyzer._check_prerequisites("Python", student_skills)
    
    assert has_prereqs is True
    assert len(missing) == 0


def test_prioritize_gaps(analyzer):
    """Test skill gap prioritization."""
    skill_gaps = [
        {
            "skill_name": "Docker",
            "priority": "important",
            "has_prerequisites": True,
            "estimated_hours": 50
        },
        {
            "skill_name": "Git",
            "priority": "critical",
            "has_prerequisites": True,
            "estimated_hours": 30
        },
        {
            "skill_name": "React",
            "priority": "critical",
            "has_prerequisites": False,
            "estimated_hours": 20
        },
        {
            "skill_name": "SQL",
            "priority": "critical",
            "has_prerequisites": True,
            "estimated_hours": 15
        },
    ]
    
    prioritized = analyzer.prioritize_gaps(skill_gaps)
    
    # Critical skills should come first
    assert prioritized[0]["priority"] == "critical"
    assert prioritized[1]["priority"] == "critical"
    
    # Within critical, skills with prerequisites met should come first
    assert prioritized[0]["has_prerequisites"] is True
    
    # SQL should come before Git (shorter hours)
    critical_with_prereqs = [g for g in prioritized if g["priority"] == "critical" and g["has_prerequisites"]]
    assert critical_with_prereqs[0]["skill_name"] == "SQL"
    assert critical_with_prereqs[1]["skill_name"] == "Git"


def test_calculate_readiness_level_ready(analyzer):
    """Test readiness level calculation for ready students."""
    readiness = analyzer.calculate_readiness_level(95.0, 0)
    assert readiness == "ready"


def test_calculate_readiness_level_nearly_ready(analyzer):
    """Test readiness level calculation for nearly ready students."""
    readiness = analyzer.calculate_readiness_level(75.0, 1)
    assert readiness == "nearly_ready"


def test_calculate_readiness_level_needs_preparation(analyzer):
    """Test readiness level calculation for students needing preparation."""
    readiness = analyzer.calculate_readiness_level(55.0, 3)
    assert readiness == "needs_preparation"


def test_calculate_readiness_level_significant_gaps(analyzer):
    """Test readiness level calculation for students with significant gaps."""
    readiness = analyzer.calculate_readiness_level(30.0, 5)
    assert readiness == "significant_gaps"


def test_create_skill_gap_info(analyzer):
    """Test skill gap info creation."""
    student_skills = {"Python": 3, "JavaScript": 4}
    
    gap_info = analyzer._create_skill_gap_info(
        skill_name="React",
        priority="critical",
        current_proficiency=0,
        target_proficiency=3,
        student_skills=student_skills
    )
    
    assert gap_info["skill_name"] == "React"
    assert gap_info["priority"] == "critical"
    assert gap_info["difficulty"] in ["beginner", "intermediate", "advanced"]
    assert gap_info["estimated_hours"] > 0
    assert "has_prerequisites" in gap_info


def test_analyze_gaps_no_missing_skills(analyzer, mock_student):
    """Test analysis when student has all required skills."""
    career_path = Mock(spec=CareerPath)
    career_path.name = "Basic Python Developer"
    career_path.required_skills = ["Python", "JavaScript"]
    career_path.preferred_skills = []
    
    result = analyzer.analyze_gaps(mock_student, career_path)
    
    assert result["match_percentage"] == 100.0
    assert result["missing_required_count"] == 0
    assert result["overall_readiness"] == "ready"


def test_analyze_gaps_empty_career_requirements(analyzer, mock_student):
    """Test analysis with empty career requirements."""
    career_path = Mock(spec=CareerPath)
    career_path.name = "Generic Role"
    career_path.required_skills = []
    career_path.preferred_skills = []
    
    result = analyzer.analyze_gaps(mock_student, career_path)
    
    assert result["match_percentage"] == 100.0
    assert result["total_required_skills"] == 0
    assert result["missing_required_count"] == 0


def test_estimated_hours_calculation(analyzer):
    """Test estimated hours calculation for skill gaps."""
    student_skills = {}
    
    gap_info = analyzer._create_skill_gap_info(
        skill_name="Python",
        priority="critical",
        current_proficiency=0,
        target_proficiency=3,
        student_skills=student_skills
    )
    
    # Python base_hours is 40, for proficiency gap of 3
    expected_hours = 40  # 40 * (3/3)
    assert gap_info["estimated_hours"] == expected_hours

