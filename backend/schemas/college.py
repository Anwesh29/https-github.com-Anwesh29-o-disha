"""
College schemas for API responses.
"""

from pydantic import BaseModel


class CollegeResponse(BaseModel):
    """Response schema for college information."""
    
    id: str
    name: str
    city: str | None = None
    district: str | None = None
    state: str | None = None
    bput_code: str | None = None

    class Config:
        from_attributes = True

