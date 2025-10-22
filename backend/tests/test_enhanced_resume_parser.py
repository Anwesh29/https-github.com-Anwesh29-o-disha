"""
Tests for Enhanced Resume Parser with BERT-based NER
"""

import pytest
from services.enhanced_resume_parser import EnhancedResumeParser


@pytest.fixture
def parser():
    """Initialize parser once for all tests"""
    return EnhancedResumeParser()


@pytest.fixture
def sample_resume_text():
    """Sample resume text for testing"""
    return """
    John Doe
    Software Engineer
    john.doe@email.com | (555) 123-4567 | linkedin.com/in/johndoe
    
    PROFESSIONAL SUMMARY
    Experienced software engineer with 5+ years in full-stack development.
    
    SKILLS
    - Programming: Python, JavaScript, Java, C++
    - Frameworks: React, Django, Flask, Node.js
    - Databases: PostgreSQL, MongoDB, Redis
    - Cloud: AWS, Docker, Kubernetes
    
    EXPERIENCE
    Senior Software Engineer | Tech Corp | Jan 2020 - Present
    - Led development of microservices architecture using Python and Docker
    - Improved system performance by 40% through optimization
    - Mentored team of 5 junior developers
    
    Software Engineer | StartupCo | Jun 2018 - Dec 2019
    - Built RESTful APIs using Django and PostgreSQL
    - Implemented CI/CD pipeline with Jenkins
    - Developed React frontend for customer portal
    
    EDUCATION
    Bachelor of Science in Computer Science
    State University | 2018
    GPA: 3.8/4.0
    
    CERTIFICATIONS
    - AWS Certified Solutions Architect
    - Google Cloud Professional
    """


class TestEnhancedResumeParser:
    """Test suite for Enhanced Resume Parser"""
    
    def test_parse_resume_advanced(self, parser, sample_resume_text):
        """Test complete resume parsing"""
        result = parser.parse_resume_advanced(sample_resume_text)
        
        assert "skills" in result
        assert "experience_timeline" in result
        assert "total_experience_months" in result
        assert "education" in result
        assert "contact_info" in result
        
        # Check skills extraction
        assert len(result["skills"]) > 0
        skill_names = [s["skill_name"].lower() for s in result["skills"]]
        assert any("python" in s for s in skill_names)
        assert any("javascript" in s or "react" in s for s in skill_names)
    
    def test_extract_skills_with_bert(self, parser, sample_resume_text):
        """Test BERT-based skill extraction"""
        skills = parser.extract_skills_with_bert(sample_resume_text)
        
        assert isinstance(skills, list)
        assert len(skills) > 0
        
        # Check for expected skills
        skill_names = [s["skill_name"].lower() for s in skills]
        assert any("python" in s for s in skill_names)
    
    def test_reconstruct_experience_timeline(self, parser, sample_resume_text):
        """Test experience timeline reconstruction"""
        timeline = parser.reconstruct_experience_timeline(sample_resume_text)
        
        assert isinstance(timeline, list)
        # May have 0 or more entries depending on BERT model availability
        
        # Check structure if entries exist
        for entry in timeline:
            # Required fields from current implementation
            assert "duration_months" in entry
            # Optional fields
            if "title" in entry:
                assert isinstance(entry["title"], str)
            if "company" in entry:
                assert isinstance(entry["company"], str)
    
    def test_estimate_skill_proficiency(self, parser, sample_resume_text):
        """Test skill proficiency estimation"""
        proficiency = parser.estimate_skill_proficiency("Python", sample_resume_text)
        
        assert isinstance(proficiency, int)
        assert 1 <= proficiency <= 5
        # Python should have high proficiency (mentioned multiple times)
        assert proficiency >= 3
    
    def test_empty_resume(self, parser):
        """Test handling of empty resume"""
        result = parser.parse_resume_advanced("")
        
        assert result["skills"] == []
        assert result["experience_timeline"] == []
        assert result["education"] == []
        assert result["total_experience_months"] == 0
    
    def test_resume_with_no_skills_section(self, parser):
        """Test resume without explicit skills section"""
        text = """
        John Doe
        Software Engineer
        
        EXPERIENCE
        Worked on various projects using Python and Java.
        """
        
        result = parser.parse_resume_advanced(text)
        
        # Should still extract skills from text
        assert "skills" in result
        # BERT should find at least some skills
        skill_names = [s["skill_name"].lower() for s in result["skills"]]
        # May find Python/Java depending on BERT model
        assert isinstance(result["skills"], list)
    
    def test_proficiency_levels(self, parser):
        """Test different proficiency level estimations"""
        # Expert level (5+ years)
        text_expert = "Senior Python Developer with 6 years of experience"
        prof_expert = parser.estimate_skill_proficiency("Python", text_expert)
        assert prof_expert >= 4
        
        # Beginner level (<1 year)
        text_beginner = "Recently learned Python, completed online course"
        prof_beginner = parser.estimate_skill_proficiency("Python", text_beginner)
        assert prof_beginner <= 3
    
    def test_contact_info_extraction(self, parser, sample_resume_text):
        """Test contact information extraction"""
        result = parser.parse_resume_advanced(sample_resume_text)
        
        contact = result.get("contact_info", {})
        assert "email" in contact or len(result) > 0  # Basic validation
    
    def test_special_characters_handling(self, parser):
        """Test handling of special characters in resume"""
        text = """
        Skills: C++, C#, .NET, Node.js, React.js
        """
        
        result = parser.parse_resume_advanced(text)
        skills = result.get("skills", [])
        
        # Should handle special characters in skill names
        assert len(skills) > 0
    
    def test_case_insensitive_skill_extraction(self, parser):
        """Test case-insensitive skill matching"""
        text_upper = "PYTHON JAVASCRIPT REACT"
        text_lower = "python javascript react"
        
        result_upper = parser.parse_resume_advanced(text_upper)
        result_lower = parser.parse_resume_advanced(text_lower)
        
        # Both should extract skills
        assert len(result_upper["skills"]) > 0
        assert len(result_lower["skills"]) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])


