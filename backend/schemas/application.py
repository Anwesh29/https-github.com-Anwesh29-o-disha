"""
Pydantic schemas for application-related endpoints.
"""

from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional
from .job import JobListResponse


class ApplicationCreate(BaseModel):
    """Schema for creating an application."""
    job_id: str = Field(..., description="UUID of job to apply to")
    cover_letter: Optional[str] = Field(None, max_length=2000, description="Custom cover letter")
    use_ai_cover_letter: bool = Field(True, description="Whether to generate cover letter with AI")
    custom_notes: Optional[str] = Field(None, description="Additional notes for AI cover letter generation")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "job_id": "123e4567-e89b-12d3-a456-426614174000",
                "use_ai_cover_letter": True,
                "custom_notes": "I'm particularly interested in the machine learning aspects of this role and have worked on similar projects."
            }
        }
    )


class ApplicationResponse(BaseModel):
    """Schema for application response."""
    id: str
    student_id: str
    job_id: str
    status: str
    match_score: Optional[int]
    cover_letter: Optional[str]
    applied_at: datetime
    updated_at: datetime
    viewed_by_employer: bool
    
    model_config = ConfigDict(from_attributes=True)


class MyApplicationResponse(BaseModel):
    """Schema for student's application with nested job details."""
    id: str
    student_id: str
    job_id: str
    status: str
    match_score: Optional[int]
    cover_letter: Optional[str]
    applied_at: datetime
    updated_at: datetime
    viewed_by_employer: bool
    job: JobListResponse
    
    model_config = ConfigDict(from_attributes=True)


class ApplicationWithStudentResponse(BaseModel):
    """Schema for application response with student details (employer view)."""
    id: str
    student_id: str
    job_id: str
    status: str
    match_score: Optional[int]
    cover_letter: Optional[str]
    applied_at: datetime
    updated_at: datetime
    viewed_by_employer: bool
    
    # Student details
    student_first_name: Optional[str] = None
    student_last_name: Optional[str] = None
    student_branch: Optional[str] = None
    student_year: Optional[int] = None
    student_cgpa: Optional[float] = None
    student_career_readiness_score: Optional[int] = None
    student_resume_url: Optional[str] = None
    student_skills: Optional[list] = Field(default_factory=list, description="Top 5 student skills")
    
    model_config = ConfigDict(from_attributes=True)


class InterviewDetails(BaseModel):
    """Schema for interview invitation details."""
    date: Optional[str] = Field(None, description="Interview date (e.g., '2024-01-15')")
    time: Optional[str] = Field(None, description="Interview time (e.g., '2:00 PM IST')")
    location: Optional[str] = Field(None, description="Interview location or meeting link")
    notes: Optional[str] = Field(None, description="Additional instructions for the interview")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "date": "2024-01-15",
                "time": "2:00 PM IST",
                "location": "https://meet.google.com/abc-defg-hij or Office Building A, 3rd Floor",
                "notes": "Please bring your resume and be prepared to discuss your recent projects."
            }
        }
    )


class ApplicationStatusUpdate(BaseModel):
    """Schema for updating application status."""
    status: str = Field(..., pattern="^(applied|screening|shortlisted|interviewed|offered|rejected|withdrawn)$")
    notes: Optional[str] = Field(None, description="Internal notes for status change")
    interview_details: Optional[InterviewDetails] = Field(None, description="Interview details when transitioning to 'interviewed' status")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "status": "shortlisted",
                "notes": "Strong technical background, matches our requirements well."
            }
        }
    )


class GenerateCoverLetterRequest(BaseModel):
    """Schema for generating cover letter."""
    job_id: str = Field(..., description="UUID of job")
    custom_notes: Optional[str] = Field(None, description="Additional context for AI generation")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "job_id": "123e4567-e89b-12d3-a456-426614174000",
                "custom_notes": "I have completed a relevant internship in this domain and am passionate about the company's mission."
            }
        }
    )


class GenerateCoverLetterResponse(BaseModel):
    """Schema for cover letter generation response."""
    cover_letter: str = Field(..., description="Generated cover letter text")
    job_title: str = Field(..., description="Job title for context")
    company_name: str = Field(..., description="Company name")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "cover_letter": "I am writing to express my strong interest in the Full Stack Developer position...",
                "job_title": "Full Stack Developer Intern",
                "company_name": "Tech Corp"
            }
        }
    )


class ApplicationStatusHistory(BaseModel):
    """Schema for application status change history."""
    application_id: str
    old_status: str
    new_status: str
    changed_by: str
    changed_at: datetime
    notes: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)


class ApplicationAnalytics(BaseModel):
    """Schema for application funnel analytics."""
    job_id: str
    total_applications: int = 0
    status_distribution: dict = Field(default_factory=dict, description="Count of applications in each status")
    avg_match_score: Optional[float] = None
    conversion_rates: dict = Field(default_factory=dict, description="Conversion rates between stages")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "job_id": "123e4567-e89b-12d3-a456-426614174000",
                "total_applications": 50,
                "status_distribution": {
                    "applied": 20,
                    "screening": 15,
                    "shortlisted": 10,
                    "interviewed": 3,
                    "offered": 2
                },
                "avg_match_score": 78.5,
                "conversion_rates": {
                    "view_to_apply": 12.5,
                    "applied_to_shortlisted": 20.0,
                    "shortlisted_to_offered": 20.0
                }
            }
        }
    )
