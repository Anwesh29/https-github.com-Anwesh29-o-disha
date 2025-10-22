"""Tests for CRS Calculator service"""
import pytest
from datetime import datetime, timedelta
from services.crs_calculator import CRSCalculator
from models import Student, StudentSkill, Certification, Project


@pytest.fixture
def calculator():
    """Return CRSCalculator instance"""
    return CRSCalculator()


@pytest.fixture
def sample_student():
    """Create a sample student with mock data"""
    student = Student(
        id="test-student-1",
        email="test@example.com",
        first_name="Test",
        last_name="Student",
        college_id="test-college-1",
        branch="CSE",
        year=3,
        cgpa=8.5,
        github_url="https://github.com/testuser",
        linkedin_url="https://linkedin.com/in/testuser",
        profile_completeness=85,
        updated_at=datetime.utcnow()
    )
    
    # Add skills
    student.skills = [
        StudentSkill(skill_name="Python", proficiency_level=4, years_of_experience=2, verified=True),
        StudentSkill(skill_name="JavaScript", proficiency_level=3, years_of_experience=1, verified=False),
        StudentSkill(skill_name="SQL", proficiency_level=3, years_of_experience=1, verified=True),
    ]
    
    # Add certifications
    student.certifications = [
        Certification(certification_name="AWS Certified Developer", issuing_organization="Amazon"),
        Certification(certification_name="Leadership Essentials", issuing_organization="LinkedIn"),
    ]
    
    # Add projects
    student.projects = [
        Project(
            title="E-commerce Platform",
            description="Full-stack web app",
            start_date=datetime.utcnow() - timedelta(days=180),
            end_date=None,  # Ongoing
            team_size=4
        ),
        Project(
            title="ML Model",
            description="Prediction model",
            start_date=datetime.utcnow() - timedelta(days=60),
            end_date=datetime.utcnow() - timedelta(days=30),
            team_size=2
        ),
    ]
    
    return student


def test_calculate_crs_returns_all_components(calculator, sample_student):
    """Test that CRS calculation returns all required components"""
    result = calculator.calculate_crs(sample_student)
    
    assert "overall_score" in result
    assert "technical_skills_score" in result
    assert "academic_score" in result
    assert "soft_skills_score" in result
    assert "industry_alignment_score" in result
    assert "profile_quality_score" in result
    assert "breakdown" in result
    assert "calculated_at" in result
    
    # Overall score should be between 0 and 100
    assert 0 <= result["overall_score"] <= 100
    
    # Component scores should sum approximately to overall score
    component_sum = (
        result["technical_skills_score"] +
        result["academic_score"] +
        result["soft_skills_score"] +
        result["industry_alignment_score"] +
        result["profile_quality_score"]
    )
    assert abs(component_sum - result["overall_score"]) < 1  # Allow rounding difference


def test_technical_skills_with_no_skills(calculator):
    """Test technical skills score with empty skills list"""
    student = Student(
        id="test",
        email="test@example.com",
        first_name="Test",
        last_name="User",
        college_id="test-college",
        branch="CSE",
        year=2
    )
    student.skills = []
    
    score, breakdown = calculator._calculate_technical_skills(student)
    
    assert score == 0.0
    assert breakdown["metrics"]["skill_count"] == 0
    assert len(breakdown["suggestions"]) > 0


def test_technical_skills_with_multiple_skills(calculator, sample_student):
    """Test technical skills calculation with multiple skills"""
    score, breakdown = calculator._calculate_technical_skills(sample_student)
    
    assert score > 0
    assert score <= 35  # Max weight for technical skills
    assert breakdown["metrics"]["skill_count"] == 3
    assert breakdown["metrics"]["verified_count"] == 2
    assert "explanation" in breakdown
    assert "suggestions" in breakdown


def test_academic_with_high_cgpa(calculator):
    """Test academic score with high CGPA and high-demand branch"""
    student = Student(
        id="test",
        email="test@example.com",
        first_name="Test",
        last_name="User",
        college_id="test-college",
        branch="CSE",
        year=3,
        cgpa=9.5
    )
    
    score, breakdown = calculator._calculate_academic(student)
    
    assert score > 15  # Should be high
    assert score <= 20  # Max weight
    assert breakdown["metrics"]["is_high_demand_branch"] == True
    assert breakdown["metrics"]["cgpa"] == 9.5


def test_academic_with_low_cgpa(calculator):
    """Test academic score with lower CGPA"""
    student = Student(
        id="test",
        email="test@example.com",
        first_name="Test",
        last_name="User",
        college_id="test-college",
        branch="MECH",
        year=3,
        cgpa=6.0
    )
    
    score, breakdown = calculator._calculate_academic(student)
    
    assert score < 15  # Should be lower
    assert score >= 0
    assert breakdown["metrics"]["is_high_demand_branch"] == False


def test_soft_skills_with_certifications(calculator, sample_student):
    """Test soft skills calculation with certifications"""
    score, breakdown = calculator._calculate_soft_skills(sample_student)
    
    assert score > 0
    assert score <= 15  # Max weight
    assert breakdown["metrics"]["certification_count"] == 2
    assert breakdown["metrics"]["soft_skill_certs"] >= 1  # "Leadership Essentials"
    assert breakdown["metrics"]["team_projects"] == 2


def test_industry_alignment_with_projects(calculator, sample_student):
    """Test industry alignment with projects and URLs"""
    score, breakdown = calculator._calculate_industry_alignment(sample_student)
    
    assert score > 0
    assert score <= 15  # Max weight
    assert breakdown["metrics"]["project_count"] == 2
    assert breakdown["metrics"]["has_github"] == True
    assert breakdown["metrics"]["has_linkedin"] == True
    assert breakdown["metrics"]["recent_projects"] >= 1  # At least one ongoing project


def test_profile_quality_complete_profile(calculator, sample_student):
    """Test profile quality with complete profile"""
    sample_student.resume_url = "https://s3.aws.com/resume.pdf"
    
    score, breakdown = calculator._calculate_profile_quality(sample_student)
    
    assert score > 10  # Should be high
    assert score <= 15  # Max weight
    assert breakdown["metrics"]["has_resume"] == True
    assert breakdown["metrics"]["recently_updated"] == True
    assert breakdown["metrics"]["profile_completeness"] == 85


def test_crs_with_minimal_profile(calculator):
    """Test CRS calculation with minimal student data"""
    student = Student(
        id="test",
        email="test@example.com",
        first_name="Test",
        last_name="User",
        college_id="test-college",
        branch="CSE",
        year=1,
        cgpa=7.0,
        profile_completeness=30
    )
    student.skills = []
    student.certifications = []
    student.projects = []
    
    result = calculator.calculate_crs(student)
    
    # Should not crash with minimal data
    assert "overall_score" in result
    assert result["overall_score"] < 50  # Should be low with minimal data
    assert result["overall_score"] >= 0


def test_crs_weights_sum_to_100(calculator):
    """Test that component weights sum to 100"""
    total_weight = (
        calculator.TECHNICAL_SKILLS_WEIGHT +
        calculator.ACADEMIC_WEIGHT +
        calculator.SOFT_SKILLS_WEIGHT +
        calculator.INDUSTRY_ALIGNMENT_WEIGHT +
        calculator.PROFILE_QUALITY_WEIGHT
    )
    assert total_weight == 100


def test_suggestions_provided_for_improvement(calculator):
    """Test that suggestions are provided when scores are low"""
    student = Student(
        id="test",
        email="test@example.com",
        first_name="Test",
        last_name="User",
        college_id="test-college",
        branch="CSE",
        year=2,
        cgpa=6.5,
        profile_completeness=40
    )
    student.skills = [
        StudentSkill(skill_name="Python", proficiency_level=2, years_of_experience=0, verified=False)
    ]
    student.certifications = []
    student.projects = []
    
    result = calculator.calculate_crs(student)
    
    # All components should have suggestions
    assert len(result["breakdown"]["technical_skills"]["suggestions"]) > 0
    assert len(result["breakdown"]["soft_skills"]["suggestions"]) > 0
    assert len(result["breakdown"]["industry_alignment"]["suggestions"]) > 0
    assert len(result["breakdown"]["profile_quality"]["suggestions"]) > 0

