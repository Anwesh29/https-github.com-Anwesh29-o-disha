"""
Pydantic schemas for Resume Intelligence Suite endpoints.
"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Dict, List, Optional, Any


class ResumeVersionCreate(BaseModel):
    """Schema for creating a new resume version."""
    version_name: str = Field(..., min_length=1, max_length=100, description="User-friendly version name")
    version_type: str = Field(..., description="Version type: technical, research, startup, general, custom")
    customizations: Optional[Dict[str, Any]] = Field(None, description="Custom data for resume builder")
    
    class Config:
        json_schema_extra = {
            "example": {
                "version_name": "Technical Resume - Software Engineer",
                "version_type": "technical",
                "customizations": {}
            }
        }


class ResumeVersionResponse(BaseModel):
    """Schema for resume version response."""
    id: str
    student_id: str
    version_name: str
    version_type: str
    resume_url: str
    resume_filename: str
    file_format: str
    is_primary: bool
    ats_score: Optional[int] = None
    quality_score: Optional[int] = None
    applications_count: int = 0
    response_count: int = 0
    interview_count: int = 0
    success_rate: Optional[float] = None
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}


class ATSScoreBreakdown(BaseModel):
    """Breakdown for a single ATS score component."""
    component_name: str = Field(..., description="Component name (format, keywords, structure, readability)")
    score: float = Field(..., ge=0, le=100, description="Component score (0-100)")
    weight: float = Field(..., description="Weight of this component in overall score")
    issues: List[str] = Field(default=[], description="List of issues found")
    recommendations: List[str] = Field(default=[], description="Recommendations for improvement")


class ATSScoreResponse(BaseModel):
    """Response schema for ATS compatibility score."""
    overall_score: int = Field(..., ge=0, le=100, description="Overall ATS score (0-100)")
    grade: str = Field(..., description="Overall grade: Excellent, Good, Fair, Needs Improvement")
    format_score: ATSScoreBreakdown
    keyword_score: ATSScoreBreakdown
    structure_score: ATSScoreBreakdown
    readability_score: ATSScoreBreakdown
    top_issues: List[str] = Field(default=[], description="Top critical issues to fix")
    top_recommendations: List[str] = Field(default=[], description="Top recommendations")


class QualityScoreBreakdown(BaseModel):
    """Breakdown for a single quality score component."""
    component_name: str = Field(..., description="Component name")
    score: float = Field(..., ge=0, le=100, description="Component score (0-100)")
    weight: float = Field(..., description="Weight of this component")
    details: Dict[str, Any] = Field(default={}, description="Detailed metrics")


class ResumeQualityResponse(BaseModel):
    """Response schema for resume quality score."""
    overall_score: int = Field(..., ge=0, le=100, description="Overall quality score (0-100)")
    content_quality: QualityScoreBreakdown
    action_verbs: QualityScoreBreakdown
    quantification: QualityScoreBreakdown
    formatting: QualityScoreBreakdown
    strengths: List[str] = Field(default=[], description="Resume strengths")
    weaknesses: List[str] = Field(default=[], description="Areas for improvement")
    improvement_suggestions: List[str] = Field(default=[], description="Specific improvement suggestions")
    common_mistakes: List[str] = Field(default=[], description="Common mistakes detected")


class ResumeAnalysisResponse(BaseModel):
    """Combined ATS and quality analysis response."""
    ats_analysis: ATSScoreResponse = Field(..., description="ATS compatibility analysis")
    quality_analysis: ResumeQualityResponse = Field(..., description="Content quality analysis")
    extracted_data: Dict[str, Any] = Field(default={}, description="Extracted data from enhanced parser")
    generated_at: str = Field(..., description="When this analysis was generated")


class ResumeBuilderRequest(BaseModel):
    """Request schema for resume builder."""
    template_name: str = Field(..., description="Template to use: modern, classic, minimal")
    version_name: str = Field(..., min_length=1, max_length=100, description="Name for this resume version")
    version_type: str = Field(..., description="Version type: technical, research, startup, general, custom")
    customizations: Optional[Dict[str, Any]] = Field(None, description="Custom sections, colors, fonts")
    auto_generate_summary: bool = Field(True, description="Auto-generate professional summary")
    
    class Config:
        json_schema_extra = {
            "example": {
                "template_name": "modern",
                "version_name": "Software Engineer Resume",
                "version_type": "technical",
                "auto_generate_summary": True,
                "customizations": {}
            }
        }


class ResumeBuilderResponse(BaseModel):
    """Response schema for resume builder."""
    resume_version_id: str = Field(..., description="ID of created resume version")
    resume_url: str = Field(..., description="S3 URL of generated resume PDF")
    preview_url: Optional[str] = Field(None, description="Preview URL if available")
    ats_score: int = Field(..., description="ATS score of generated resume")
    quality_score: int = Field(..., description="Quality score of generated resume")
    message: str = Field(..., description="Success message")


class ResumeVersionPerformance(BaseModel):
    """Performance metrics for a single resume version."""
    version_id: str
    version_name: str
    version_type: str
    applications_count: int = Field(..., description="Number of applications using this version")
    response_count: int = Field(..., description="Number of employer responses (views, shortlists)")
    interview_count: int = Field(..., description="Number of interviews from this version")
    success_rate: float = Field(..., description="Response rate (response_count / applications_count)")
    avg_match_score: Optional[float] = Field(None, description="Average match score of applications")
    ats_score: Optional[int] = Field(None, description="ATS score of this version")
    quality_score: Optional[int] = Field(None, description="Quality score of this version")


class ResumeABTestingResponse(BaseModel):
    """Response schema for A/B testing results."""
    versions: List[ResumeVersionPerformance] = Field(..., description="Performance of all versions")
    best_performing_version: Optional[str] = Field(None, description="Version ID with highest success rate")
    recommendations: List[str] = Field(default=[], description="Which version to use for which job types")
    total_applications: int = Field(..., description="Total applications across all versions")
    average_success_rate: float = Field(..., description="Average success rate across all versions")


class SkillExtraction(BaseModel):
    """Schema for extracted skill information."""
    skill_name: str
    category: str
    source: str


class ResumeUploadResponse(BaseModel):
    """Enhanced response schema for resume upload."""
    message: str
    resume_url: str
    resume_filename: str
    extracted_skills: List[SkillExtraction] = Field(default=[], description="Skills extracted from resume with metadata")
    version_id: str = Field(..., description="Resume version ID")
    ats_score: Optional[int] = Field(None, description="ATS compatibility score")
    quality_score: Optional[int] = Field(None, description="Resume quality score")
    recommendations: List[str] = Field(default=[], description="Improvement recommendations")


class TemplateInfo(BaseModel):
    """Information about a resume template."""
    id: str = Field(..., description="Template ID")
    name: str = Field(..., description="Template name")
    description: str = Field(..., description="Template description")
    preview_image_url: str = Field(..., description="Preview image URL")


class TemplateListResponse(BaseModel):
    """Response schema for listing available templates."""
    templates: List[TemplateInfo]


class ResumeValidationResponse(BaseModel):
    """Response schema for resume data validation."""
    is_valid: bool = Field(..., description="Whether student has minimum required data")
    missing_fields: List[str] = Field(default=[], description="Required fields that are missing")
    warnings: List[str] = Field(default=[], description="Recommended fields that are missing")
    can_build_resume: bool = Field(..., description="Whether resume can be built with current data")

