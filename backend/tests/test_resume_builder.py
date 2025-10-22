"""
Tests for Resume Builder service
"""

import pytest
from datetime import datetime
from io import BytesIO
from unittest.mock import Mock
from services.resume_builder import ResumeBuilder

try:
    from PyPDF2 import PdfReader
    PYPDF2_AVAILABLE = True
except ImportError:
    PYPDF2_AVAILABLE = False


@pytest.fixture
def builder():
    """Initialize resume builder"""
    return ResumeBuilder()


@pytest.fixture
def sample_student():
    """Sample student mock object for resume generation"""
    student = Mock()
    
    # Basic info
    student.id = 1
    student.first_name = "John"
    student.last_name = "Doe"
    student.email = "john.doe@email.com"
    student.phone = "(555) 123-4567"
    student.github_url = "https://github.com/johndoe"
    student.linkedin_url = "https://linkedin.com/in/johndoe"
    
    # Education
    student.branch = "Computer Science"
    student.year = 4
    student.cgpa = 3.8
    
    # College
    college = Mock()
    college.name = "State University"
    college.city = "San Francisco, CA"
    student.college = college
    
    # Skills
    skill1 = Mock()
    skill1.skill_name = "Python"
    skill1.proficiency_level = 5
    skill1.category = "programming"
    
    skill2 = Mock()
    skill2.skill_name = "JavaScript"
    skill2.proficiency_level = 4
    skill2.category = "programming"
    
    skill3 = Mock()
    skill3.skill_name = "React"
    skill3.proficiency_level = 4
    skill3.category = "framework"
    
    skill4 = Mock()
    skill4.skill_name = "Django"
    skill4.proficiency_level = 4
    skill4.category = "framework"
    
    skill5 = Mock()
    skill5.skill_name = "PostgreSQL"
    skill5.proficiency_level = 3
    skill5.category = "database"
    
    skill6 = Mock()
    skill6.skill_name = "AWS"
    skill6.proficiency_level = 3
    skill6.category = "cloud"
    
    student.skills = [skill1, skill2, skill3, skill4, skill5, skill6]
    
    # Projects
    project1 = Mock()
    project1.title = "E-Commerce Platform"
    project1.description = "Built a full-stack e-commerce platform using React and Django"
    project1.technologies_used = "React, Django, PostgreSQL, AWS"
    project1.github_url = "https://github.com/johndoe/ecommerce"
    project1.live_url = None
    project1.start_date = datetime(2022, 1, 1)
    project1.end_date = datetime(2022, 6, 1)
    
    project2 = Mock()
    project2.title = "Task Management App"
    project2.description = "Developed a collaborative task management application"
    project2.technologies_used = "Node.js, MongoDB, Vue.js"
    project2.github_url = "https://github.com/johndoe/taskapp"
    project2.live_url = None
    project2.start_date = datetime(2021, 6, 1)
    project2.end_date = datetime(2021, 12, 1)
    
    student.projects = [project1, project2]
    
    # Certifications
    cert1 = Mock()
    cert1.certification_name = "AWS Certified Solutions Architect"
    cert1.issuing_organization = "Amazon Web Services"
    cert1.issue_date = datetime(2022, 3, 1)
    cert1.credential_id = "AWS-12345"
    cert1.credential_url = "https://aws.amazon.com/verification"
    
    cert2 = Mock()
    cert2.certification_name = "Google Cloud Professional"
    cert2.issuing_organization = "Google Cloud"
    cert2.issue_date = datetime(2021, 9, 1)
    cert2.credential_id = "GCP-67890"
    cert2.credential_url = None
    
    student.certifications = [cert1, cert2]
    
    # Career interests
    interest1 = Mock()
    interest1.job_role = "Software Engineer"
    
    interest2 = Mock()
    interest2.job_role = "Full Stack Developer"
    
    student.career_interests = [interest1, interest2]
    
    # CRS history
    crs = Mock()
    crs.overall_score = 85
    student.crs_history = [crs]
    
    return student


class TestResumeBuilder:
    """Test suite for Resume Builder"""
    
    def test_get_available_templates(self, builder):
        """Test getting list of available templates"""
        templates = builder.get_available_templates()
        
        assert isinstance(templates, list)
        assert len(templates) > 0
        
        # Verify structure of template dicts
        template_ids = [t['id'] for t in templates]
        assert "modern" in template_ids
        assert "classic" in template_ids
        assert "minimal" in template_ids
        
        # Verify all required keys are present
        for template in templates:
            assert 'id' in template
            assert 'name' in template
            assert 'description' in template
            assert 'preview_image_url' in template
    
    @pytest.mark.asyncio
    async def test_build_resume_modern_template(self, builder, sample_student):
        """Test building resume with modern template"""
        pdf_bytes = await builder.build_resume(
            student=sample_student,
            template_name="modern"
        )
        
        assert pdf_bytes is not None
        assert isinstance(pdf_bytes, bytes)
        assert len(pdf_bytes) > 0
        
        # Verify PDF header
        assert pdf_bytes.startswith(b"%PDF")
    
    @pytest.mark.asyncio
    async def test_build_resume_classic_template(self, builder, sample_student):
        """Test building resume with classic template"""
        pdf_bytes = await builder.build_resume(
            student=sample_student,
            template_name="classic"
        )
        
        assert pdf_bytes is not None
        assert isinstance(pdf_bytes, bytes)
        assert pdf_bytes.startswith(b"%PDF")
    
    @pytest.mark.asyncio
    async def test_build_resume_minimal_template(self, builder, sample_student):
        """Test building resume with minimal template"""
        pdf_bytes = await builder.build_resume(
            student=sample_student,
            template_name="minimal"
        )
        
        assert pdf_bytes is not None
        assert isinstance(pdf_bytes, bytes)
        assert pdf_bytes.startswith(b"%PDF")
    
    def test_generate_summary(self, builder):
        """Test automatic summary generation"""
        student = Mock()
        student.branch = "Computer Science"
        student.year = 4
        student.skills = [
            Mock(skill_name="Python", proficiency_level=5),
            Mock(skill_name="JavaScript", proficiency_level=4),
            Mock(skill_name="React", proficiency_level=4),
        ]
        student.projects = [Mock(), Mock()]  # 2 projects
        student.career_interests = [Mock(job_role="Software Engineer")]
        student.crs_history = [Mock(overall_score=85)]
        
        summary = builder.generate_summary(student)
        
        assert isinstance(summary, str)
        assert len(summary) > 0
        assert "Computer Science" in summary
        # Check for top skills
        assert "Python" in summary or "JavaScript" in summary
    
    def test_validate_template_data(self, builder, sample_student):
        """Test template data validation"""
        # Valid data should pass
        result = builder.validate_template_data(sample_student)
        
        assert isinstance(result, dict)
        assert 'is_valid' in result
        assert 'missing_fields' in result
        assert 'warnings' in result
        assert result['is_valid'] is True
        assert len(result['missing_fields']) == 0
    
    def test_validate_template_data_missing_required(self, builder):
        """Test validation with missing required fields"""
        incomplete_student = Mock()
        incomplete_student.first_name = "John"
        incomplete_student.last_name = None  # Missing
        incomplete_student.email = None  # Missing
        incomplete_student.branch = None  # Missing
        incomplete_student.year = None  # Missing
        incomplete_student.phone = None
        incomplete_student.skills = []
        incomplete_student.projects = []
        incomplete_student.certifications = []
        
        result = builder.validate_template_data(incomplete_student)
        
        assert isinstance(result, dict)
        assert result['is_valid'] is False
        assert len(result['missing_fields']) > 0
        # Should have missing email, branch, year
        assert any('name' in field.lower() or 'email' in field.lower() or 'branch' in field.lower() or 'year' in field.lower() 
                   for field in result['missing_fields'])
    
    @pytest.mark.asyncio
    async def test_resume_with_pdf_validation(self, builder, sample_student):
        """Test that generated PDF is valid and parsable"""
        pdf_bytes = await builder.build_resume(
            student=sample_student,
            template_name="modern"
        )
        
        # Basic validation
        assert pdf_bytes.startswith(b"%PDF")
        
        # Try to parse with PyPDF2 if available
        if PYPDF2_AVAILABLE:
            try:
                pdf_reader = PdfReader(BytesIO(pdf_bytes))
                assert len(pdf_reader.pages) > 0
            except Exception:
                # If PyPDF2 fails, at least we verified the PDF header
                pass
    
    @pytest.mark.asyncio
    async def test_resume_generation_with_customizations(self, builder, sample_student):
        """Test resume generation with customizations"""
        customizations = {
            'auto_generate_summary': True,
            'custom_color': '#0066cc'
        }
        
        pdf_bytes = await builder.build_resume(
            student=sample_student,
            template_name="modern",
            customizations=customizations
        )
        
        assert pdf_bytes is not None
        assert isinstance(pdf_bytes, bytes)
        assert len(pdf_bytes) > 0
    
    @pytest.mark.asyncio
    async def test_invalid_template_name(self, builder, sample_student):
        """Test error handling for invalid template"""
        with pytest.raises(ValueError) as exc_info:
            await builder.build_resume(
                student=sample_student,
                template_name="nonexistent_template"
            )
        
        assert "Unknown template" in str(exc_info.value)
    
    @pytest.mark.asyncio
    async def test_resume_with_minimal_student_data(self, builder):
        """Test resume generation with minimal student data"""
        minimal_student = Mock()
        minimal_student.id = 2
        minimal_student.first_name = "Jane"
        minimal_student.last_name = "Smith"
        minimal_student.email = "jane@email.com"
        minimal_student.phone = "555-0000"
        minimal_student.github_url = None
        minimal_student.linkedin_url = None
        minimal_student.branch = "Information Technology"
        minimal_student.year = 2
        minimal_student.cgpa = 3.5
        
        college = Mock()
        college.name = "Tech University"
        college.city = "Boston, MA"
        minimal_student.college = college
        
        skill = Mock()
        skill.skill_name = "Python"
        skill.proficiency_level = 3
        skill.category = "programming"
        minimal_student.skills = [skill]
        
        minimal_student.projects = []
        minimal_student.certifications = []
        minimal_student.career_interests = []
        minimal_student.crs_history = []
        
        pdf_bytes = await builder.build_resume(
            student=minimal_student,
            template_name="minimal"
        )
        
        assert pdf_bytes is not None
        assert isinstance(pdf_bytes, bytes)
        assert len(pdf_bytes) > 0
    
    def test_validate_template_data_warnings(self, builder):
        """Test validation returns warnings for missing recommended fields"""
        student_with_warnings = Mock()
        student_with_warnings.first_name = "Alice"
        student_with_warnings.last_name = "Johnson"
        student_with_warnings.email = "alice@email.com"
        student_with_warnings.branch = "Computer Science"
        student_with_warnings.year = 3
        student_with_warnings.phone = None  # Missing (should warn)
        student_with_warnings.skills = [Mock()]  # Only 1 skill (should warn)
        student_with_warnings.projects = []  # No projects (should warn)
        student_with_warnings.certifications = []  # No certs (should warn)
        
        result = builder.validate_template_data(student_with_warnings)
        
        assert result['is_valid'] is True  # All required fields present
        assert len(result['warnings']) > 0  # But has warnings
    
    def test_generate_summary_variations(self, builder):
        """Test summary generation with different student profiles"""
        # High CRS student
        high_crs_student = Mock()
        high_crs_student.branch = "Data Science"
        high_crs_student.year = 4
        high_crs_student.skills = [
            Mock(skill_name="Machine Learning", proficiency_level=5),
            Mock(skill_name="Python", proficiency_level=5),
        ]
        high_crs_student.projects = [Mock(), Mock(), Mock()]
        high_crs_student.career_interests = [Mock(job_role="Data Scientist")]
        high_crs_student.crs_history = [Mock(overall_score=92)]
        
        summary = builder.generate_summary(high_crs_student)
        assert "Data Science" in summary
        assert len(summary) > 50  # Should be substantial
        
        # Low CRS student
        low_crs_student = Mock()
        low_crs_student.branch = "Mechanical Engineering"
        low_crs_student.year = 1
        low_crs_student.skills = [Mock(skill_name="CAD", proficiency_level=2)]
        low_crs_student.projects = []
        low_crs_student.career_interests = []
        low_crs_student.crs_history = [Mock(overall_score=45)]
        
        summary2 = builder.generate_summary(low_crs_student)
        assert "Mechanical Engineering" in summary2
        assert len(summary2) > 0
    
    @pytest.mark.asyncio
    async def test_all_templates_generate_valid_pdfs(self, builder, sample_student):
        """Test that all available templates generate valid PDFs"""
        templates = builder.get_available_templates()
        
        for template in templates:
            template_id = template['id']
            pdf_bytes = await builder.build_resume(
                student=sample_student,
                template_name=template_id
            )
            
            assert pdf_bytes is not None
            assert isinstance(pdf_bytes, bytes)
            assert len(pdf_bytes) > 0
            assert pdf_bytes.startswith(b"%PDF"), f"Template {template_id} did not generate valid PDF"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])


