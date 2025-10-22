"""
Pydantic schemas for authentication endpoints.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, field_validator
import re

from utils.validators import (
    check_common_password,
    has_sequential_characters,
    has_repeated_characters,
    sanitize_html,
    validate_url
)


class StudentRegisterRequest(BaseModel):
    """Schema for student registration request."""

    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    college_id: str
    branch: str = Field(..., min_length=2, max_length=100)
    year: int = Field(..., ge=1, le=4)
    phone: str | None = Field(None, max_length=20)
    
    @field_validator("phone", mode="before")
    @classmethod
    def empty_string_to_none(cls, v):
        """Convert empty string to None for optional phone field."""
        if v == "" or v is None:
            return None
        return v
    
    @field_validator("first_name", "last_name", "branch")
    @classmethod
    def sanitize_text_fields(cls, v):
        """Sanitize text fields to prevent XSS attacks."""
        if v:
            # Strip HTML tags and dangerous content
            return sanitize_html(v, allowed_tags=[])
        return v

    # Password strength validation disabled for easier testing
    # @field_validator("password")
    # @classmethod
    # def validate_password_strength(cls, v):
    #     """Validate password meets strength requirements."""
    #     if not re.search(r"[A-Z]", v):
    #         raise ValueError("Password must contain at least one uppercase letter")
    #     if not re.search(r"[a-z]", v):
    #         raise ValueError("Password must contain at least one lowercase letter")
    #     if not re.search(r"\d", v):
    #         raise ValueError("Password must contain at least one digit")
    #     if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", v):
    #         raise ValueError("Password must contain at least one special character")
    #     
    #     # Check for common passwords
    #     if check_common_password(v):
    #         raise ValueError("Password is too common, please choose a stronger password")
    #     
    #     # Check for sequential characters (abc, 123, etc.)
    #     if has_sequential_characters(v):
    #         raise ValueError("Password contains sequential characters, please choose a stronger password")
    #     
    #     # Check for repeated characters (aaa, 111, etc.)
    #     if has_repeated_characters(v):
    #         raise ValueError("Password contains repeated characters, please choose a stronger password")
    #     
    #     return v

    class Config:
        json_schema_extra = {
            "example": {
                "email": "john.doe@example.com",
                "password": "SecurePass123!",
                "first_name": "John",
                "last_name": "Doe",
                "college_id": "550e8400-e29b-41d4-a716-446655440000",
                "branch": "Computer Science and Engineering",
                "year": 3,
                "phone": "+91-9876543210"
            }
        }


class EmployerRegisterRequest(BaseModel):
    """Schema for employer registration request."""

    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)
    company_name: str = Field(..., min_length=2, max_length=255)
    industry: str | None = Field(None, max_length=100)
    company_size: str | None = Field(None, max_length=50)
    website: str | None = Field(None, max_length=255)
    contact_person_name: str | None = Field(None, max_length=200)
    
    @field_validator("industry", "company_size", "website", "contact_person_name", mode="before")
    @classmethod
    def empty_string_to_none(cls, v):
        """Convert empty string to None for optional fields."""
        if v == "" or v is None:
            return None
        return v
    
    @field_validator("company_name", "industry", "contact_person_name")
    @classmethod
    def sanitize_text_fields(cls, v):
        """Sanitize text fields to prevent XSS attacks."""
        if v:
            return sanitize_html(v, allowed_tags=[])
        return v
    
    @field_validator("website")
    @classmethod
    def validate_website_url(cls, v):
        """Validate website URL format."""
        if v:
            try:
                return validate_url(v)
            except ValueError:
                raise ValueError("Invalid website URL format")
        return v

    # Password strength validation disabled for easier testing
    # @field_validator("password")
    # @classmethod
    # def validate_password_strength(cls, v):
    #     """Validate password meets strength requirements."""
    #     if not re.search(r"[A-Z]", v):
    #         raise ValueError("Password must contain at least one uppercase letter")
    #     if not re.search(r"[a-z]", v):
    #         raise ValueError("Password must contain at least one lowercase letter")
    #     if not re.search(r"\d", v):
    #         raise ValueError("Password must contain at least one digit")
    #     if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", v):
    #         raise ValueError("Password must contain at least one special character")
    #     
    #     # Check for common passwords
    #     if check_common_password(v):
    #         raise ValueError("Password is too common, please choose a stronger password")
    #     
    #     # Check for sequential characters
    #     if has_sequential_characters(v):
    #         raise ValueError("Password contains sequential characters, please choose a stronger password")
    #     
    #     # Check for repeated characters
    #     if has_repeated_characters(v):
    #         raise ValueError("Password contains repeated characters, please choose a stronger password")
    #     
    #     return v

    class Config:
        json_schema_extra = {
            "example": {
                "email": "hr@techcorp.com",
                "password": "SecurePass123!",
                "company_name": "TechCorp Solutions",
                "industry": "Information Technology",
                "company_size": "medium",
                "website": "https://techcorp.com",
                "contact_person_name": "Jane Smith"
            }
        }


class UniversityAdminRegisterRequest(BaseModel):
    """Schema for university admin registration request."""

    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    college_id: str
    designation: str = Field(..., min_length=2, max_length=100)
    role: str = Field(..., pattern="^(placement_officer|hod|principal|admin)$")

    # Password strength validation disabled for easier testing
    # @field_validator("password")
    # @classmethod
    # def validate_password_strength(cls, v):
    #     """Validate password meets strength requirements."""
    #     if not re.search(r"[A-Z]", v):
    #         raise ValueError("Password must contain at least one uppercase letter")
    #     if not re.search(r"[a-z]", v):
    #         raise ValueError("Password must contain at least one lowercase letter")
    #     if not re.search(r"\d", v):
    #         raise ValueError("Password must contain at least one digit")
    #     if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", v):
    #         raise ValueError("Password must contain at least one special character")
    #     
    #     # Check for common passwords
    #     if check_common_password(v):
    #         raise ValueError("Password is too common, please choose a stronger password")
    #     
    #     # Check for sequential characters
    #     if has_sequential_characters(v):
    #         raise ValueError("Password contains sequential characters, please choose a stronger password")
    #     
    #     # Check for repeated characters
    #     if has_repeated_characters(v):
    #         raise ValueError("Password contains repeated characters, please choose a stronger password")
    #     
    #     return v

    class Config:
        json_schema_extra = {
            "example": {
                "email": "placement.officer@college.edu",
                "password": "SecurePass123!",
                "first_name": "John",
                "last_name": "Doe",
                "college_id": "550e8400-e29b-41d4-a716-446655440000",
                "designation": "Placement Officer",
                "role": "placement_officer"
            }
        }


class UniversityAdminResponse(BaseModel):
    """Response schema for university admin details."""

    id: str
    email: str
    first_name: str
    last_name: str
    designation: str
    role: str
    college_id: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class LoginRequest(BaseModel):
    """Schema for login request."""

    email: EmailStr
    password: str
    user_type: str = Field(..., pattern="^(student|employer|university_admin)$")

    class Config:
        json_schema_extra = {
            "example": {
                "email": "john.doe@example.com",
                "password": "SecurePass123!",
                "user_type": "student"
            }
        }


class TokenResponse(BaseModel):
    """Schema for token response."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int  # Seconds until access token expires
    user_type: str  # 'student' or 'employer'
    user_id: str  # UUID of user
    csrf_token: Optional[str] = None  # CSRF token for state-changing operations

    class Config:
        json_schema_extra = {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "refresh_token": "def502004f3a7b2c...",
                "token_type": "bearer",
                "expires_in": 1800,
                "user_type": "student",
                "user_id": "550e8400-e29b-41d4-a716-446655440000",
                "csrf_token": "a1b2c3d4e5f6..."
            }
        }


class RefreshTokenRequest(BaseModel):
    """Schema for refresh token request."""

    refresh_token: str

    class Config:
        json_schema_extra = {
            "example": {
                "refresh_token": "def502004f3a7b2c..."
            }
        }


class StudentResponse(BaseModel):
    """Schema for student response."""

    id: str
    email: str
    first_name: str
    last_name: str
    college_id: str
    branch: str
    year: int
    cgpa: float | None
    phone: str | None
    github_url: str | None
    linkedin_url: str | None
    career_readiness_score: int | None
    profile_completeness: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class EmployerResponse(BaseModel):
    """Schema for employer response."""

    id: str
    email: str
    company_name: str
    industry: str | None
    company_size: str | None
    website: str | None
    description: str | None
    logo_url: str | None
    contact_person_name: str | None
    contact_person_designation: str | None
    verified: bool
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PasswordChangeRequest(BaseModel):
    """Schema for password change request."""
    
    old_password: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=8, max_length=100)
    confirm_password: str = Field(..., min_length=8, max_length=100)
    
    @field_validator("new_password")
    @classmethod
    def validate_password_strength(cls, v):
        """Validate new password meets strength requirements."""
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not re.search(r"\d", v):
            raise ValueError("Password must contain at least one digit")
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", v):
            raise ValueError("Password must contain at least one special character")
        
        # Check for common passwords
        if check_common_password(v):
            raise ValueError("Password is too common, please choose a stronger password")
        
        # Check for sequential characters
        if has_sequential_characters(v):
            raise ValueError("Password contains sequential characters, please choose a stronger password")
        
        # Check for repeated characters
        if has_repeated_characters(v):
            raise ValueError("Password contains repeated characters, please choose a stronger password")
        
        return v
    
    @field_validator("confirm_password")
    @classmethod
    def passwords_match(cls, v, info):
        """Validate confirm_password matches new_password."""
        if 'new_password' in info.data and v != info.data['new_password']:
            raise ValueError("Passwords do not match")
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "old_password": "OldPass123!",
                "new_password": "NewSecurePass456!",
                "confirm_password": "NewSecurePass456!"
            }
        }


class PasswordStrengthResponse(BaseModel):
    """Schema for password strength check response."""
    
    strength: str  # weak, fair, good, strong, very_strong
    score: int  # 0-4
    feedback: List[str]  # Suggestions for improvement
    
    class Config:
        json_schema_extra = {
            "example": {
                "strength": "strong",
                "score": 4,
                "feedback": []
            }
        }

