"""
Pydantic schemas for career recommendation endpoints.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any


class CareerPathInfo(BaseModel):
    """Career path information"""
    id: str
    name: str = Field(..., description="Career path name")
    category: Optional[str] = Field(None, description="Career category")
    description: Optional[str] = Field(None, description="Career path description")
    avg_salary_range: str = Field(..., description="Average salary range (e.g., '₹4-8 LPA')")
    job_count_estimate: Optional[int] = Field(None, description="Estimated number of available jobs")
    growth_rate: Optional[str] = Field(None, description="Career growth rate")


class RecommendationExplanation(BaseModel):
    """Explanation for why a career is recommended"""
    why_recommended: str = Field(..., description="Human-readable explanation of why this career is recommended")
    matching_skills: List[str] = Field(default=[], description="Skills student has that match this career")
    skill_gaps: List[str] = Field(default=[], description="Skills student needs to acquire")
    gap_severity: str = Field(..., description="Severity of skill gaps: low, medium, high")
    estimated_time_to_ready: str = Field(..., description="Estimated time to bridge gaps (e.g., '2-3 months')")
    cluster_insight: Optional[str] = Field(None, description="Insight from clustering (e.g., 'Students like you often succeed in this path')")


class CareerRecommendation(BaseModel):
    """Single career recommendation"""
    career_path: CareerPathInfo
    match_score: int = Field(..., ge=0, le=100, description="Match score (0-100)")
    rank: int = Field(..., ge=1, description="Rank in recommendation list (1=best match)")
    explanation: RecommendationExplanation


class CareerRecommendationsRequest(BaseModel):
    """Request for career recommendations"""
    top_k: int = Field(default=3, ge=1, le=10, description="Number of recommendations to return")
    filters: Optional[Dict[str, Any]] = Field(None, description="Optional filters (category, min_salary, etc.)")


class CareerRecommendationsResponse(BaseModel):
    """Response with career recommendations"""
    recommendations: List[CareerRecommendation] = Field(..., description="Top career path recommendations")
    total_careers_analyzed: int = Field(..., description="Total number of career paths analyzed")
    generated_at: str = Field(..., description="Timestamp when recommendations were generated")
    cached: bool = Field(default=False, description="Whether results came from cache")
    model_version: str = Field(..., description="Version of the recommendation model used")

