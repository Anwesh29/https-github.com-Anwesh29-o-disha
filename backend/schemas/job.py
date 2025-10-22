"""
Pydantic schemas for job-related endpoints.
"""

from pydantic import BaseModel, Field, field_validator, ConfigDict
from datetime import datetime, date
from typing import Optional, List


class JobSkillBase(BaseModel):
    """Base schema for job skills."""
    skill_name: str = Field(..., min_length=1, max_length=100)
    importance: str = Field(..., pattern="^(required|preferred)$")
    min_proficiency: Optional[int] = Field(None, ge=1, le=5)


class JobSkillCreate(JobSkillBase):
    """Schema for creating a job skill."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "skill_name": "Python",
                "importance": "required",
                "min_proficiency": 3
            }
        }
    )


class JobSkillResponse(JobSkillBase):
    """Schema for job skill response."""
    id: str
    job_id: str
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class JobBase(BaseModel):
    """Base schema for jobs."""
    title: str = Field(..., min_length=5, max_length=255)
    description: str = Field(..., min_length=50, description="Detailed job description")
    job_type: str = Field(..., pattern="^(internship|full_time|contract|part_time)$")
    location: Optional[str] = Field(None, max_length=255)
    remote_allowed: bool = False
    salary_min: Optional[int] = Field(None, ge=0, description="Minimum salary in INR")
    salary_max: Optional[int] = Field(None, ge=0, description="Maximum salary in INR")
    experience_required: int = Field(default=0, ge=0, description="Experience required in months")
    openings: int = Field(default=1, ge=1, le=100)
    application_deadline: Optional[date] = None
    
    @field_validator('salary_max')
    @classmethod
    def validate_salary_range(cls, v, info):
        """Ensure salary_max >= salary_min if both provided."""
        if v is not None and info.data.get('salary_min') is not None:
            if v < info.data['salary_min']:
                raise ValueError('salary_max must be greater than or equal to salary_min')
        return v
    
    @field_validator('application_deadline')
    @classmethod
    def validate_deadline(cls, v):
        """Ensure application deadline is in the future."""
        if v is not None and v < date.today():
            raise ValueError('application_deadline must be in the future')
        return v


class JobCreate(JobBase):
    """Schema for creating a job."""
    skills: List[JobSkillCreate] = Field(default_factory=list, description="Skills required for the job")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Full Stack Developer Intern",
                "description": "We are looking for a talented full stack developer intern to join our team. The ideal candidate should have experience with React, Node.js, and MongoDB. You will work on building scalable web applications and collaborate with cross-functional teams.",
                "job_type": "internship",
                "location": "Bangalore",
                "remote_allowed": True,
                "salary_min": 15000,
                "salary_max": 25000,
                "experience_required": 0,
                "openings": 2,
                "application_deadline": "2025-12-31",
                "skills": [
                    {"skill_name": "React", "importance": "required", "min_proficiency": 3},
                    {"skill_name": "Node.js", "importance": "required", "min_proficiency": 3},
                    {"skill_name": "MongoDB", "importance": "preferred", "min_proficiency": 2}
                ]
            }
        }
    )


class JobUpdate(BaseModel):
    """Schema for updating a job."""
    title: Optional[str] = Field(None, min_length=5, max_length=255)
    description: Optional[str] = Field(None, min_length=50)
    job_type: Optional[str] = Field(None, pattern="^(internship|full_time|contract|part_time)$")
    location: Optional[str] = Field(None, max_length=255)
    remote_allowed: Optional[bool] = None
    salary_min: Optional[int] = Field(None, ge=0)
    salary_max: Optional[int] = Field(None, ge=0)
    experience_required: Optional[int] = Field(None, ge=0)
    openings: Optional[int] = Field(None, ge=1, le=100)
    application_deadline: Optional[date] = None
    status: Optional[str] = Field(None, pattern="^(draft|active|closed|filled)$")
    skills: Optional[List[JobSkillCreate]] = None


class JobResponse(JobBase):
    """Schema for job response."""
    id: str
    employer_id: str
    status: str
    views_count: int
    applications_count: int
    skills: List[JobSkillResponse]
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class JobListResponse(BaseModel):
    """Schema for job list response (subset for listings)."""
    id: str
    title: str
    job_type: str
    location: Optional[str]
    remote_allowed: bool
    salary_min: Optional[int]
    salary_max: Optional[int]
    applications_count: int
    created_at: datetime
    employer_company_name: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)


class JobSearchFilters(BaseModel):
    """Schema for job search filters."""
    job_type: Optional[str] = None
    location: Optional[str] = None
    remote_only: bool = False
    min_salary: Optional[int] = None
    max_salary: Optional[int] = None
    skills: Optional[List[str]] = None
    search_query: Optional[str] = None


class PaginatedJobsResponse(BaseModel):
    """Schema for paginated jobs response."""
    jobs: List[JobListResponse]
    total: int = Field(..., description="Total count of jobs matching filters")
    page: int = Field(..., description="Current page number")
    page_size: int
    total_pages: int

