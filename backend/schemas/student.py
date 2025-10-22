"""
Pydantic schemas for student profile management.
"""

from pydantic import BaseModel, Field, field_validator
from datetime import datetime, date
from typing import List, Optional, Dict

from utils.validators import sanitize_html, validate_url


# StudentSkill Schemas
class StudentSkillBase(BaseModel):
    """Base schema for student skills."""
    skill_name: str = Field(..., min_length=1, max_length=100)
    proficiency_level: int = Field(
        ..., 
        ge=1, 
        le=5, 
        description="1=Beginner, 2=Elementary, 3=Intermediate, 4=Advanced, 5=Expert"
    )
    years_of_experience: Optional[int] = Field(None, ge=0, le=50)


class StudentSkillCreate(StudentSkillBase):
    """Schema for creating a student skill."""
    
    class Config:
        json_schema_extra = {
            "example": {
                "skill_name": "Python",
                "proficiency_level": 4,
                "years_of_experience": 3
            }
        }


class StudentSkillResponse(StudentSkillBase):
    """Schema for student skill response."""
    id: str
    student_id: str
    verified: bool
    source: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Certification Schemas
class CertificationBase(BaseModel):
    """Base schema for certifications."""
    certification_name: str = Field(..., min_length=1, max_length=255)
    issuing_organization: str = Field(..., min_length=1, max_length=255)
    issue_date: date
    expiry_date: Optional[date] = None
    credential_id: Optional[str] = Field(None, max_length=255)
    credential_url: Optional[str] = Field(None, max_length=500)
    description: Optional[str] = None


class CertificationCreate(CertificationBase):
    """Schema for creating a certification."""
    
    @field_validator("certification_name", "issuing_organization", "description")
    @classmethod
    def sanitize_text_fields(cls, v):
        """Sanitize text fields to prevent XSS attacks."""
        if v:
            return sanitize_html(v, allowed_tags=[])
        return v
    
    @field_validator("credential_url")
    @classmethod
    def validate_credential_url(cls, v):
        """Validate credential URL."""
        if v:
            try:
                return validate_url(v)
            except ValueError:
                raise ValueError("Invalid credential URL format")
        return v
    
    @field_validator('expiry_date')
    @classmethod
    def validate_expiry_date(cls, v, info):
        """Ensure expiry_date is after issue_date if provided."""
        if v and 'issue_date' in info.data:
            issue_date = info.data['issue_date']
            if v < issue_date:
                raise ValueError('Expiry date must be after issue date')
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "certification_name": "AWS Certified Solutions Architect",
                "issuing_organization": "Amazon Web Services",
                "issue_date": "2024-01-15",
                "credential_id": "AWS-12345",
                "credential_url": "https://aws.amazon.com/verification/12345"
            }
        }


class CertificationResponse(CertificationBase):
    """Schema for certification response."""
    id: str
    student_id: str
    verified: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Project Schemas
class ProjectBase(BaseModel):
    """Base schema for projects."""
    title: str = Field(..., min_length=1, max_length=255)
    description: str = Field(..., min_length=10)
    tech_stack: Optional[List[str]] = None
    role: Optional[str] = Field(None, max_length=100)
    github_url: Optional[str] = Field(None, max_length=500)
    demo_url: Optional[str] = Field(None, max_length=500)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    team_size: Optional[int] = Field(None, ge=1, le=100)
    project_type: Optional[str] = Field(None, max_length=50)


class ProjectCreate(ProjectBase):
    """Schema for creating a project."""
    template_id: Optional[str] = Field(None, description="Template ID if created from a template")
    
    @field_validator("title", "description", "role")
    @classmethod
    def sanitize_text_fields(cls, v):
        """Sanitize text fields to prevent XSS attacks."""
        if v:
            # Allow basic formatting for description, strip all for others
            allowed_tags = ['b', 'i', 'em', 'strong', 'p', 'br', 'ul', 'ol', 'li'] if len(v) > 100 else []
            return sanitize_html(v, allowed_tags=allowed_tags)
        return v
    
    @field_validator("github_url", "demo_url")
    @classmethod
    def validate_project_urls(cls, v):
        """Validate project URL fields."""
        if v:
            try:
                return validate_url(v)
            except ValueError:
                raise ValueError("Invalid project URL format")
        return v
    
    @field_validator('end_date')
    @classmethod
    def validate_end_date(cls, v, info):
        """Ensure end_date is after start_date if both provided."""
        if v and 'start_date' in info.data:
            start_date = info.data['start_date']
            if start_date and v < start_date:
                raise ValueError('End date must be after start date')
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "E-commerce Platform",
                "description": "Built a full-stack e-commerce platform with React and Node.js",
                "tech_stack": ["React", "Node.js", "MongoDB", "Express"],
                "role": "Full Stack Developer",
                "github_url": "https://github.com/user/ecommerce",
                "project_type": "personal",
                "template_id": "uuid-of-template"
            }
        }


class ProjectUpdate(BaseModel):
    """Schema for updating a project (all fields optional)."""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, min_length=10)
    tech_stack: Optional[List[str]] = None
    role: Optional[str] = Field(None, max_length=100)
    github_url: Optional[str] = Field(None, max_length=500)
    demo_url: Optional[str] = Field(None, max_length=500)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_featured: Optional[bool] = None
    team_size: Optional[int] = Field(None, ge=1, le=100)
    project_type: Optional[str] = Field(None, max_length=50)


class ProjectResponse(ProjectBase):
    """Schema for project response."""
    id: str
    student_id: str
    is_featured: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Student Profile Schemas
class StudentProfileUpdate(BaseModel):
    """Schema for updating student profile."""
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)
    cgpa: Optional[float] = Field(None, ge=0.0, le=10.0)
    github_url: Optional[str] = Field(None, max_length=255)
    linkedin_url: Optional[str] = Field(None, max_length=255)
    branch: Optional[str] = Field(None, max_length=100)
    year: Optional[int] = Field(None, ge=1, le=4)
    bio: Optional[str] = Field(None, max_length=2000)
    portfolio_url: Optional[str] = Field(None, max_length=255)
    
    @field_validator("first_name", "last_name", "branch", "bio")
    @classmethod
    def sanitize_text_fields(cls, v):
        """Sanitize text fields to prevent XSS attacks."""
        if v:
            # Allow basic formatting tags for bio, but strip all for others
            allowed_tags = ['b', 'i', 'em', 'strong', 'p', 'br'] if v else []
            return sanitize_html(v, allowed_tags=allowed_tags if len(v) > 100 else [])
        return v
    
    @field_validator("github_url", "linkedin_url", "portfolio_url")
    @classmethod
    def validate_profile_urls(cls, v):
        """Validate URL fields."""
        if v:
            try:
                return validate_url(v)
            except ValueError as e:
                raise ValueError(f"Invalid URL: {str(e)}")
        return v


class StudentProfileResponse(BaseModel):
    """Schema for complete student profile response."""
    id: str
    email: str
    first_name: str
    last_name: str
    college_id: str
    branch: str
    year: int
    cgpa: Optional[float]
    phone: Optional[str]
    github_url: Optional[str]
    linkedin_url: Optional[str]
    career_readiness_score: Optional[int]
    profile_completeness: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    # Nested relationships
    skills: List[StudentSkillResponse] = []
    certifications: List[CertificationResponse] = []
    projects: List[ProjectResponse] = []
    
    # Resume info
    resume_url: Optional[str] = None
    resume_filename: Optional[str] = None
    resume_uploaded_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# Resume Upload Response
class ResumeUploadResponse(BaseModel):
    """Schema for resume upload response."""
    resume_url: str
    resume_filename: str
    extracted_skills: List[Dict[str, str]]
    message: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "resume_url": "https://bucket.s3.region.amazonaws.com/resumes/uuid_resume.pdf",
                "resume_filename": "resume.pdf",
                "extracted_skills": [
                    {"skill_name": "Python", "category": "programming_languages", "source": "resume_parsed"}
                ],
                "message": "Resume uploaded and parsed successfully"
            }
        }

