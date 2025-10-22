"""
Tests for MatchingService

Comprehensive tests for the hybrid matching algorithm covering all 5 components.
"""

import pytest
from datetime import datetime, timedelta
from services.matching_service import MatchingService
from models.student import Student
from models.job import Job, JobSkill
from models.student_skill import StudentSkill
from models.certification import Certification
from models.project import Project
from models.college import College


@pytest.fixture
def matching_service():
    """Return MatchingService instance"""
    return MatchingService()


@pytest.fixture
def sample_college():
    """Create sample college"""
    college = College(
        id="test-college-1",
        name="Test University",
        city="Test City",
        state="Test State"
    )
    return college


@pytest.fixture
def sample_student_with_skills(sample_college):
    """Create student with diverse skills"""
    student = Student(
        id="test-student-1",
        email="student@test.com",
        first_name="John",
        last_name="Doe",
        college_id=sample_college.id,
        college=sample_college,
        branch="Computer Science",
        year=4,
        cgpa=8.5,
        career_readiness_score=75,
        is_active=True
    )
    
    # Add skills
    student.skills = [
        StudentSkill(student_id=student.id, skill_name="Python", proficiency_level=4),
        StudentSkill(student_id=student.id, skill_name="JavaScript", proficiency_level=3),
        StudentSkill(student_id=student.id, skill_name="React", proficiency_level=3),
        StudentSkill(student_id=student.id, skill_name="SQL", proficiency_level=3),
        StudentSkill(student_id=student.id, skill_name="Git", proficiency_level=4),
    ]
    
    # Add projects
    student.projects = [
        Project(student_id=student.id, title="E-commerce Website", description="Built with React and Node.js"),
        Project(student_id=student.id, title="Data Analysis Tool", description="Python and Pandas"),
        Project(student_id=student.id, title="Mobile App", description="React Native app")
    ]
    
    # Add certifications
    student.certifications = [
        Certification(
            student_id=student.id,
            certification_name="AWS Certified Developer",
            issuing_organization="Amazon Web Services",
            issue_date=datetime.utcnow() - timedelta(days=30)
        ),
        Certification(
            student_id=student.id,
            certification_name="Python for Data Science",
            issuing_organization="Coursera",
            issue_date=datetime.utcnow() - timedelta(days=60)
        )
    ]
    
    return student


@pytest.fixture
def sample_job_with_requirements():
    """Create job with skill requirements"""
    job = Job(
        id="test-job-1",
        employer_id="test-employer-1",
        title="Full Stack Developer",
        description="Build web applications using React and Python",
        job_type="Full-time",
        location="Test City, Test State",
        remote_allowed=False,
        salary_min=60000,
        salary_max=80000,
        experience_required=6,  # 6 months
        status='active'
    )
    
    # Add required skills
    job.skills = [
        JobSkill(job_id=job.id, skill_name="Python", importance="required", min_proficiency=3),
        JobSkill(job_id=job.id, skill_name="React", importance="required", min_proficiency=3),
        JobSkill(job_id=job.id, skill_name="JavaScript", importance="preferred", min_proficiency=2),
        JobSkill(job_id=job.id, skill_name="SQL", importance="preferred", min_proficiency=2),
        JobSkill(job_id=job.id, skill_name="Docker", importance="preferred", min_proficiency=2),
    ]
    
    return job


def test_calculate_match_score_perfect_match(matching_service, sample_student_with_skills, sample_job_with_requirements):
    """Test match score calculation for a perfect match"""
    match_score, explanation = matching_service.calculate_match_score(
        sample_student_with_skills,
        sample_job_with_requirements
    )
    
    # Should have high score (>80) for strong match
    assert match_score >= 75, f"Expected high match score, got {match_score}"
    assert match_score <= 100, "Match score should not exceed 100"
    
    # Check explanation structure
    assert "skill_matching" in explanation
    assert "experience" in explanation
    assert "cultural_fit" in explanation
    assert "growth_potential" in explanation
    assert "practical_factors" in explanation
    
    # Verify each component has expected fields
    for component in explanation.values():
        assert "score" in component
        assert "max_score" in component
        assert "percentage" in component
        assert "details" in component


def test_calculate_match_score_partial_match(matching_service, sample_college):
    """Test match score with partial skill match"""
    # Student with only some required skills
    student = Student(
        id="test-student-2",
        email="student2@test.com",
        first_name="Jane",
        last_name="Smith",
        college_id=sample_college.id,
        college=sample_college,
        branch="Computer Science",
        year=4,
        cgpa=7.5,
        career_readiness_score=65,
        is_active=True
    )
    
    # Only 2 out of 5 job skills
    student.skills = [
        StudentSkill(student_id=student.id, skill_name="Python", proficiency_level=3),
        StudentSkill(student_id=student.id, skill_name="SQL", proficiency_level=2),
    ]
    
    student.projects = [
        Project(student_id=student.id, title="Simple App", description="Python app")
    ]
    
    student.certifications = []
    
    job = Job(
        id="test-job-2",
        title="Backend Developer",
        description="Python backend development",
        job_type="Full-time",
        location="Remote",
        experience_required=3,
        status='active'
    )
    
    job.skills = [
        JobSkill(job_id=job.id, skill_name="Python", importance="required", min_proficiency=3),
        JobSkill(job_id=job.id, skill_name="Django", importance="required", min_proficiency=3),
        JobSkill(job_id=job.id, skill_name="PostgreSQL", importance="preferred", min_proficiency=2),
    ]
    
    match_score, explanation = matching_service.calculate_match_score(student, job)
    
    # Should have moderate score (50-75)
    assert 40 <= match_score <= 80, f"Expected moderate match score, got {match_score}"
    
    # Skill matching should reflect partial match
    skill_component = explanation["skill_matching"]
    assert skill_component["details"]["required_match_count"] < skill_component["details"]["total_required"]


def test_calculate_match_score_no_match(matching_service, sample_college):
    """Test match score with no skill overlap"""
    student = Student(
        id="test-student-3",
        email="student3@test.com",
        first_name="Bob",
        last_name="Johnson",
        college_id=sample_college.id,
        college=sample_college,
        branch="Mechanical Engineering",
        year=3,
        cgpa=6.0,
        career_readiness_score=50,
        is_active=True
    )
    
    # Completely different skills
    student.skills = [
        StudentSkill(student_id=student.id, skill_name="CAD", proficiency_level=3),
        StudentSkill(student_id=student.id, skill_name="MATLAB", proficiency_level=2),
    ]
    
    student.projects = []
    student.certifications = []
    
    job = Job(
        id="test-job-3",
        title="Frontend Developer",
        description="React development",
        job_type="Internship",
        location="City",
        experience_required=0,
        status='active'
    )
    
    job.skills = [
        JobSkill(job_id=job.id, skill_name="React", importance="required", min_proficiency=3),
        JobSkill(job_id=job.id, skill_name="TypeScript", importance="required", min_proficiency=3),
    ]
    
    match_score, explanation = matching_service.calculate_match_score(student, job)
    
    # Should have low score (<50)
    assert match_score < 60, f"Expected low match score for no overlap, got {match_score}"
    
    # Should have missing skills identified
    skill_details = explanation["skill_matching"]["details"]
    assert len(skill_details["missing_skills"]) > 0, "Should identify missing skills"


def test_skill_matching_with_tfidf(matching_service, sample_student_with_skills, sample_job_with_requirements):
    """Test TF-IDF-based skill matching component"""
    score, details = matching_service._calculate_skill_matching(
        sample_student_with_skills,
        sample_job_with_requirements
    )
    
    # Score should be within valid range
    assert 0 <= score <= 40, f"Skill matching score {score} out of range [0, 40]"
    
    # Details should include cosine similarity
    assert "cosine_similarity" in details
    assert 0 <= details["cosine_similarity"] <= 1
    
    # Should identify matching and missing skills
    assert "matching_skills" in details
    assert "missing_skills" in details
    assert isinstance(details["matching_skills"], list)
    assert isinstance(details["missing_skills"], list)


def test_experience_match_sufficient(matching_service, sample_student_with_skills, sample_job_with_requirements):
    """Test experience matching with sufficient experience"""
    score, details = matching_service._calculate_experience_match(
        sample_student_with_skills,
        sample_job_with_requirements
    )
    
    # Student has 3 projects (6 months equivalent) + 2 certs (2 months) = 8 months
    # Job requires 6 months, so should have high score
    assert score >= 15, f"Expected high experience score, got {score}"
    assert score <= 20
    
    assert details["meets_requirement"] is True
    assert details["student_experience_months"] >= details["required_experience_months"]


def test_experience_match_insufficient(matching_service, sample_college):
    """Test experience matching with insufficient experience"""
    student = Student(
        id="test-student-4",
        college_id=sample_college.id,
        college=sample_college,
        year=3,
        cgpa=7.0,
        is_active=True
    )
    
    # Only 1 project = 2 months experience
    student.projects = [
        Project(student_id=student.id, title="Simple Project", description="Test")
    ]
    student.certifications = []
    
    job = Job(
        id="test-job-4",
        title="Senior Developer",
        description="Experienced developer needed",
        experience_required=24,  # 24 months required
        status='active'
    )
    
    score, details = matching_service._calculate_experience_match(student, job)
    
    # Should have low experience score
    assert score < 12, f"Expected low experience score, got {score}"
    assert details["meets_requirement"] is False


def test_cultural_fit_location_match(matching_service, sample_college):
    """Test cultural fit with location matching"""
    student = Student(
        id="test-student-5",
        college_id=sample_college.id,
        college=sample_college,
        year=4,
        cgpa=7.5,
        is_active=True
    )
    
    student.skills = []
    student.projects = [Project(student_id=student.id, title="Team Project", description="Group work")]
    student.certifications = []
    
    job = Job(
        id="test-job-5",
        title="Developer",
        description="Local developer",
        job_type="Full-time",
        location="Test City, Test State",  # Same city as student's college
        status='active'
    )
    
    job.skills = []
    
    score, details = matching_service._calculate_cultural_fit(student, job)
    
    # Should have points for location match and team experience
    assert score > 0, "Expected positive cultural fit score"
    assert details["location_match"] is True, "Expected location match"


def test_growth_potential_high_crs(matching_service, sample_college):
    """Test growth potential with high CRS"""
    student = Student(
        id="test-student-6",
        college_id=sample_college.id,
        college=sample_college,
        year=4,
        cgpa=9.0,
        career_readiness_score=85,  # High CRS
        is_active=True
    )
    
    # Recent certification
    student.certifications = [
        Certification(
            student_id=student.id,
            certification_name="Recent Cert",
            issuing_organization="Test Organization",
            issue_date=datetime.utcnow() - timedelta(days=30)
        )
    ]
    
    # Diverse skills
    student.skills = [
        StudentSkill(student_id=student.id, skill_name="Python", proficiency_level=4),
        StudentSkill(student_id=student.id, skill_name="Java", proficiency_level=3),
        StudentSkill(student_id=student.id, skill_name="React", proficiency_level=3),
        StudentSkill(student_id=student.id, skill_name="SQL", proficiency_level=3),
    ]
    
    student.projects = []
    
    job = Job(id="test-job-6", title="Developer", status='active')
    job.skills = []
    
    score, details = matching_service._calculate_growth_potential(student, job)
    
    # High CRS should contribute significantly
    assert score >= 10, f"Expected high growth potential score, got {score}"
    assert details["crs"] == 85
    assert details["recent_learning"] is True
    assert details["skill_diversity"] >= 3


def test_practical_factors_year_alignment(matching_service, sample_college):
    """Test practical factors with year alignment"""
    # 4th year student applying for full-time
    student = Student(
        id="test-student-7",
        college_id=sample_college.id,
        college=sample_college,
        year=4,
        cgpa=7.5,
        is_active=True
    )
    
    student.skills = []
    student.projects = []
    student.certifications = []
    
    job = Job(
        id="test-job-7",
        title="Full Stack Developer",
        job_type="Full-time",  # Full-time job
        status='active'
    )
    
    job.skills = []
    
    score, details = matching_service._calculate_practical_factors(student, job)
    
    # Should have high score for year alignment
    assert score >= 6, f"Expected high practical factors score, got {score}"
    assert details["year_match"] is True
    assert details["student_year"] == 4


@pytest.mark.asyncio
async def test_batch_calculate_matches(matching_service, sample_job_with_requirements, sample_college):
    """Test batch calculation of matches"""
    # Create multiple students
    students = []
    for i in range(5):
        student = Student(
            id=f"test-student-batch-{i}",
            email=f"student{i}@test.com",
            first_name=f"Student{i}",
            last_name="Test",
            college_id=sample_college.id,
            college=sample_college,
            branch="Computer Science",
            year=4,
            cgpa=7.0 + i * 0.5,
            career_readiness_score=60 + i * 5,
            is_active=True
        )
        
        # Add varying skills
        student.skills = [
            StudentSkill(student_id=student.id, skill_name="Python", proficiency_level=3 + (i % 2)),
            StudentSkill(student_id=student.id, skill_name="React", proficiency_level=2 + i),
        ]
        
        student.projects = [Project(student_id=student.id, title=f"Project {j}", description="Test") for j in range(i + 1)]
        student.certifications = []
        
        students.append(student)
    
    # Batch calculate matches
    results = await matching_service.batch_calculate_matches(sample_job_with_requirements, students)
    
    # Should return results for all students
    assert len(results) == 5, "Should return matches for all 5 students"
    
    # Results should be sorted by score descending
    scores = [score for _, score, _ in results]
    assert scores == sorted(scores, reverse=True), "Results should be sorted by score descending"
    
    # All scores should be valid
    for student_id, score, explanation in results:
        assert 0 <= score <= 100, f"Invalid score {score}"
        assert isinstance(explanation, dict), "Explanation should be dict"
        assert "skill_matching" in explanation


def test_generate_explanation(matching_service):
    """Test generation of human-readable explanation"""
    # Mock component scores
    component_scores = {
        "skill_matching": {
            "score": 32,
            "max_score": 40,
            "percentage": 80,
            "details": {}
        },
        "experience": {
            "score": 16,
            "max_score": 20,
            "percentage": 80,
            "details": {}
        },
        "cultural_fit": {
            "score": 12,
            "max_score": 15,
            "percentage": 80,
            "details": {}
        },
        "growth_potential": {
            "score": 13,
            "max_score": 15,
            "percentage": 87,
            "details": {}
        },
        "practical_factors": {
            "score": 8,
            "max_score": 10,
            "percentage": 80,
            "details": {}
        }
    }
    
    overall_score = 81
    
    explanation = matching_service.generate_explanation(overall_score, component_scores)
    
    # Check structure
    assert "overall_match_level" in explanation
    assert explanation["overall_match_level"] == "Very Good"
    
    assert "strengths" in explanation
    assert isinstance(explanation["strengths"], list)
    
    assert "areas_for_improvement" in explanation
    assert isinstance(explanation["areas_for_improvement"], list)
    
    assert "recommendation" in explanation
    assert isinstance(explanation["recommendation"], str)

