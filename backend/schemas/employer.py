"""
Pydantic schemas for employer profile management.
"""

from pydantic import BaseModel, HttpUrl, Field, ConfigDict
from typing import Optional


class EmployerProfileUpdate(BaseModel):
    """Schema for updating employer profile."""
    company_name: Optional[str] = Field(None, min_length=2, max_length=255)
    industry: Optional[str] = Field(None, max_length=100)
    company_size: Optional[str] = Field(None, max_length=50, description="startup, small, medium, large, enterprise")
    website: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    contact_person_name: Optional[str] = Field(None, max_length=200)
    contact_person_designation: Optional[str] = Field(None, max_length=100)
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "company_name": "Tech Innovations Pvt Ltd",
                "industry": "Information Technology",
                "company_size": "medium",
                "website": "https://techinnovations.com",
                "description": "We are a leading software development company specializing in AI and cloud solutions.",
                "contact_person_name": "Rajesh Kumar",
                "contact_person_designation": "HR Manager"
            }
        }
    )


class EmployerProfileResponse(BaseModel):
    """Schema for employer profile response."""
    id: str
    email: str
    company_name: str
    industry: Optional[str]
    company_size: Optional[str]
    website: Optional[str]
    description: Optional[str]
    logo_url: Optional[str]
    contact_person_name: Optional[str]
    contact_person_designation: Optional[str]
    verified: bool
    is_active: bool
    
    # Job-related statistics
    total_jobs_posted: int = 0
    active_jobs_count: int = 0
    total_applications_received: int = 0
    
    model_config = ConfigDict(from_attributes=True)


class LogoUploadResponse(BaseModel):
    """Schema for logo upload response."""
    logo_url: str
    message: str = "Logo uploaded successfully"

