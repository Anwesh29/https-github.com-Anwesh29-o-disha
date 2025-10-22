"""Pydantic schemas for Career Readiness Score responses"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Dict, List, Optional, Any


class CRSComponentBreakdown(BaseModel):
    """Breakdown for a single CRS component"""
    score: float = Field(..., description="Component score")
    max_score: float = Field(..., description="Maximum possible score for this component")
    percentage: float = Field(..., description="Percentage of max score achieved")
    metrics: Dict[str, Any] = Field(..., description="Detailed metrics for this component")
    explanation: str = Field(..., description="Human-readable explanation")
    suggestions: List[str] = Field(default=[], description="Actionable suggestions for improvement")


class CRSResponse(BaseModel):
    """Response schema for Career Readiness Score"""
    overall_score: int = Field(..., ge=0, le=100, description="Overall CRS score (0-100)")
    technical_skills: CRSComponentBreakdown
    academic: CRSComponentBreakdown
    soft_skills: CRSComponentBreakdown
    industry_alignment: CRSComponentBreakdown
    profile_quality: CRSComponentBreakdown
    calculated_at: datetime = Field(..., description="When this score was calculated")
    cached: bool = Field(default=False, description="Whether this result came from cache")


class CRSHistoryItem(BaseModel):
    """Single item in CRS history"""
    overall_score: int
    technical_skills_score: float
    academic_score: float
    soft_skills_score: float
    industry_alignment_score: float
    profile_quality_score: float
    calculated_at: datetime
    
    model_config = {"from_attributes": True}


class CRSTrendResponse(BaseModel):
    """Response schema for CRS trend analysis"""
    current_score: int
    history: List[CRSHistoryItem] = Field(..., description="Historical CRS scores ordered by date descending")
    trend: str = Field(..., description="Overall trend: improving, declining, or stable")
    change_from_previous: Optional[int] = Field(None, description="Change in score from previous calculation")

