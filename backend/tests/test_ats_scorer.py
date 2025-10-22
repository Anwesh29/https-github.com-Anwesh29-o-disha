"""
Tests for ATS Scorer service
"""

import pytest
from services.ats_scorer import ATSScorer


@pytest.fixture
def scorer():
    """Initialize ATS scorer"""
    return ATSScorer()


@pytest.fixture
def good_resume_text():
    """Well-formatted resume text"""
    return """
    JOHN DOE
    Software Engineer
    Email: john@email.com | Phone: (555) 123-4567
    
    PROFESSIONAL SUMMARY
    Experienced software engineer with expertise in Python, JavaScript, and cloud technologies.
    
    TECHNICAL SKILLS
    Languages: Python, JavaScript, Java, SQL
    Frameworks: React, Django, Flask, Node.js
    Cloud: AWS, Docker, Kubernetes, CI/CD
    Databases: PostgreSQL, MongoDB, Redis
    
    PROFESSIONAL EXPERIENCE
    
    Senior Software Engineer | Tech Corp | Jan 2020 - Present
    • Developed microservices architecture using Python and Docker
    • Improved system performance by 40% through code optimization
    • Led team of 5 engineers in agile development process
    • Implemented CI/CD pipeline reducing deployment time by 60%
    
    Software Engineer | StartupCo | Jun 2018 - Dec 2019
    • Built RESTful APIs using Django and PostgreSQL
    • Created React-based user interface for customer portal
    • Collaborated with cross-functional teams on product development
    
    EDUCATION
    Bachelor of Science in Computer Science
    State University | 2018
    GPA: 3.8/4.0
    
    CERTIFICATIONS
    AWS Certified Solutions Architect - Associate
    Google Cloud Professional Cloud Architect
    """


@pytest.fixture
def poor_resume_text():
    """Poorly formatted resume"""
    return """
    john doe
    i am a developer
    
    i worked at some company doing stuff with computers
    i know python
    """


class TestATSScorer:
    """Test suite for ATS Scorer"""
    
    def test_calculate_ats_score_good_resume(self, scorer, good_resume_text):
        """Test ATS scoring for well-formatted resume"""
        result = scorer.calculate_ats_score(
            good_resume_text, 
            good_resume_text.encode(), 
            "application/pdf"
        )
        
        # Check standardized structure
        assert "overall_score" in result
        assert "grade" in result
        assert "format_score" in result
        assert "keyword_score" in result
        assert "structure_score" in result
        assert "readability_score" in result
        assert "top_recommendations" in result
        
        # Legacy structure for backward compatibility
        assert "breakdown" in result
        assert "recommendations" in result
        
        # Good resume should score well
        assert result["overall_score"] >= 70
        assert result["breakdown"]["structure_score"] >= 70
    
    def test_calculate_ats_score_poor_resume(self, scorer, poor_resume_text):
        """Test ATS scoring for poorly formatted resume"""
        result = scorer.calculate_ats_score(
            poor_resume_text,
            poor_resume_text.encode(),
            "application/pdf"
        )
        
        assert result["overall_score"] < 70
        # Should have recommendations (both new and legacy fields)
        assert len(result["top_recommendations"]) > 0
        assert len(result["recommendations"]) > 0
    
    def test_format_analysis(self, scorer, good_resume_text):
        """Test format analysis component"""
        result = scorer.calculate_ats_score(
            good_resume_text,
            good_resume_text.encode(),
            "application/pdf"
        )
        
        breakdown = result["breakdown"]
        assert "format_score" in breakdown
        assert 0 <= breakdown["format_score"] <= 100
    
    def test_keyword_analysis(self, scorer, good_resume_text):
        """Test keyword analysis"""
        result = scorer.calculate_ats_score(
            good_resume_text,
            good_resume_text.encode(),
            "application/pdf"
        )
        
        # New standardized structure
        assert "keyword_score" in result
        keyword_comp = result["keyword_score"]
        assert "score" in keyword_comp
        assert "weight" in keyword_comp
        
        # Legacy structure still supported
        assert "breakdown" in result
        assert "keyword_score" in result["breakdown"]
    
    def test_structure_analysis(self, scorer, good_resume_text):
        """Test structure analysis"""
        result = scorer.calculate_ats_score(
            good_resume_text,
            good_resume_text.encode(),
            "application/pdf"
        )
        
        breakdown = result["breakdown"]
        assert "structure_score" in breakdown
        
        # Well-structured resume should score high
        assert breakdown["structure_score"] >= 70
    
    def test_readability_analysis(self, scorer, good_resume_text):
        """Test readability analysis"""
        result = scorer.calculate_ats_score(
            good_resume_text,
            good_resume_text.encode(),
            "application/pdf"
        )
        
        breakdown = result["breakdown"]
        assert "readability_score" in breakdown
        assert 0 <= breakdown["readability_score"] <= 100
    
    def test_generate_recommendations(self, scorer, poor_resume_text):
        """Test recommendation generation"""
        result = scorer.calculate_ats_score(
            poor_resume_text,
            poor_resume_text.encode(),
            "application/pdf"
        )
        
        recommendations = result["recommendations"]
        assert isinstance(recommendations, list)
        assert len(recommendations) > 0
        # Each recommendation should be a string
        assert all(isinstance(r, str) for r in recommendations)
    
    def test_format_issues_detection(self, scorer, good_resume_text):
        """Test format issue detection"""
        result = scorer.calculate_ats_score(
            good_resume_text,
            good_resume_text.encode(),
            "application/pdf"
        )
        
        # Check for top issues
        assert "top_issues" in result
        assert isinstance(result["top_issues"], list)
    
    def test_missing_sections_detection(self, scorer):
        """Test detection of missing resume sections"""
        text = """
        John Doe
        Developer
        I worked at a company.
        """
        
        result = scorer.calculate_ats_score(text, text.encode(), "application/pdf")
        
        # Should detect missing sections and lower scores
        assert result["overall_score"] < 60
        # Should have recommendations about missing sections
        recommendations_text = " ".join(result["recommendations"]).lower()
        assert any(word in recommendations_text for word in ["section", "experience", "skills", "education"])
    
    def test_quantification_detection(self, scorer):
        """Test detection of quantified achievements"""
        text_with_metrics = """
        EXPERIENCE
        - Increased sales by 40%
        - Reduced costs by $50,000
        - Managed team of 10 people
        """
        
        result = scorer.calculate_ats_score(
            text_with_metrics,
            text_with_metrics.encode(),
            "application/pdf"
        )
        
        # Resume with metrics should score better
        assert result["overall_score"] > 30
    
    def test_empty_resume(self, scorer):
        """Test handling of empty resume"""
        result = scorer.calculate_ats_score("", b"", "application/pdf")
        
        assert result["overall_score"] == 0
        assert len(result["recommendations"]) > 0
    
    def test_different_file_formats(self, scorer, good_resume_text):
        """Test scoring with different file formats"""
        pdf_result = scorer.calculate_ats_score(
            good_resume_text,
            good_resume_text.encode(),
            "application/pdf"
        )
        
        docx_result = scorer.calculate_ats_score(
            good_resume_text,
            good_resume_text.encode(),
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )
        
        # Both should produce valid scores
        assert 0 <= pdf_result["overall_score"] <= 100
        assert 0 <= docx_result["overall_score"] <= 100


if __name__ == "__main__":
    pytest.main([__file__, "-v"])


