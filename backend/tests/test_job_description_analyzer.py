"""
Tests for JobDescriptionAnalyzer service.
"""

import pytest
from services.job_description_analyzer import JobDescriptionAnalyzer


@pytest.fixture
def analyzer():
    """Return JobDescriptionAnalyzer instance."""
    return JobDescriptionAnalyzer()


@pytest.fixture
def sample_job_description():
    """Return sample job description for testing."""
    return """
    We are looking for a talented Full Stack Developer to join our team.
    
    Required Skills:
    - Python is required with at least 3 years of experience
    - React and Node.js are mandatory
    - Must have strong knowledge of PostgreSQL
    
    Preferred Skills:
    - Docker is a nice to have
    - AWS experience is a bonus
    - Familiarity with Redis would be desirable
    
    Experience: Minimum 3 years of professional experience required.
    Location: Bangalore (Hybrid work model with remote options)
    Salary: 8-12 LPA
    Education: Minimum CGPA of 7.0 required
    """


def test_analyze_job_description_extracts_skills(analyzer, sample_job_description):
    """Test that analyze_job_description extracts skills correctly."""
    result = analyzer.analyze_job_description(sample_job_description)
    
    # Check that skills were extracted
    assert 'required_skills' in result
    assert 'preferred_skills' in result
    assert 'all_skills' in result
    
    # Verify required skills
    required_skill_names = [s['skill_name'] for s in result['required_skills']]
    assert 'python' in [s.lower() for s in required_skill_names]
    assert 'react' in [s.lower() for s in required_skill_names]
    
    # Verify preferred skills
    preferred_skill_names = [s['skill_name'] for s in result['preferred_skills']]
    assert 'docker' in [s.lower() for s in preferred_skill_names]


def test_analyze_extracts_experience(analyzer):
    """Test that experience requirements are extracted correctly."""
    description = "Looking for a developer with 3 years of experience in Python."
    result = analyzer.analyze_job_description(description)
    
    # 3 years = 36 months
    assert result['experience_months'] == 36


def test_analyze_extracts_experience_multiple_years(analyzer):
    """Test extraction of different experience formats."""
    test_cases = [
        ("Minimum 2 years of experience", 24),
        ("At least 5+ years required", 60),
        ("0 years experience, freshers welcome", 0),
    ]
    
    for description, expected_months in test_cases:
        result = analyzer.analyze_job_description(description)
        assert result['experience_months'] == expected_months


def test_analyze_extracts_location(analyzer, sample_job_description):
    """Test that location is extracted correctly."""
    result = analyzer.analyze_job_description(sample_job_description)
    
    assert result['location'] is not None
    assert 'bangalore' in result['location'].lower()


def test_analyze_detects_remote(analyzer, sample_job_description):
    """Test that remote work detection works."""
    result = analyzer.analyze_job_description(sample_job_description)
    
    # Sample description mentions remote
    assert result['remote_allowed'] is True


def test_analyze_extracts_cgpa(analyzer, sample_job_description):
    """Test that CGPA requirement is extracted."""
    result = analyzer.analyze_job_description(sample_job_description)
    
    assert result['min_cgpa'] == 7.0


def test_analyze_extracts_salary(analyzer, sample_job_description):
    """Test that salary range is extracted."""
    result = analyzer.analyze_job_description(sample_job_description)
    
    assert result['salary_range']['min'] == 800000  # 8 LPA in INR
    assert result['salary_range']['max'] == 1200000  # 12 LPA in INR


def test_classify_required_skill(analyzer):
    """Test classification of required skills."""
    text = "Python is required for this position. Must have strong Python skills."
    importance = analyzer.classify_skill_importance(text, "Python")
    
    assert importance == "required"


def test_classify_preferred_skill(analyzer):
    """Test classification of preferred skills."""
    text = "Docker is a nice to have skill. Experience with Docker would be a bonus."
    importance = analyzer.classify_skill_importance(text, "Docker")
    
    assert importance == "preferred"


def test_extract_experience_requirement_zero_for_freshers(analyzer):
    """Test that fresher positions return 0 experience."""
    text = "Freshers are welcome to apply. No prior experience required."
    months = analyzer.extract_experience_requirement(text)
    
    assert months == 0


def test_extract_experience_requirement_years_to_months(analyzer):
    """Test conversion of years to months."""
    text = "Candidates should have 5 years of experience."
    months = analyzer.extract_experience_requirement(text)
    
    assert months == 60


def test_clean_text(analyzer):
    """Test text cleaning functionality."""
    dirty_text = "  Extra   spaces    and\n\nnewlines\t\ttabs  "
    clean = analyzer._clean_text(dirty_text)
    
    # Should normalize whitespace
    assert "  " not in clean
    assert "\n\n" not in clean
    assert "\t\t" not in clean


def test_analyze_with_no_skills_mentioned(analyzer):
    """Test analysis when no skills are explicitly mentioned."""
    description = "We are looking for a great team member to join us."
    result = analyzer.analyze_job_description(description)
    
    # Should still return valid structure
    assert isinstance(result['required_skills'], list)
    assert isinstance(result['preferred_skills'], list)
    assert isinstance(result['all_skills'], list)


def test_analyze_with_minimal_description(analyzer):
    """Test with minimal job description."""
    description = "Full Stack Developer needed."
    result = analyzer.analyze_job_description(description)
    
    # Should not crash and return default values
    assert result['experience_months'] == 0
    assert result['remote_allowed'] is False

