"""
Pydantic schemas for skill gap analysis and learning roadmap endpoints.
"""

from pydantic import BaseModel, Field
from typing import List, Optional


class SkillGapItem(BaseModel):
    """Schema for individual skill gap information."""
    skill_name: str
    priority: str  # critical, important, optional
    estimated_hours: int
    difficulty: str  # beginner, intermediate, advanced
    has_prerequisites: bool
    current_proficiency: int  # 0 if not present
    target_proficiency: int


class SkillStrength(BaseModel):
    """Schema for student's existing skills."""
    skill_name: str
    proficiency_level: int  # 1-5
    verified: bool


class SkillGapAnalysisRequest(BaseModel):
    """Request schema for skill gap analysis."""
    career_path_id: str


class SkillGapAnalysisResponse(BaseModel):
    """Response schema for skill gap analysis."""
    career_path_name: str
    total_required_skills: int
    matching_skills_count: int
    missing_required_count: int
    missing_preferred_count: int
    match_percentage: float  # 0-100
    overall_readiness: str  # ready, nearly_ready, needs_preparation, significant_gaps
    skill_gaps: List[SkillGapItem]
    strengths: List[SkillStrength]
    estimated_total_hours: int
    generated_at: str  # ISO timestamp


class LearningResourceInfo(BaseModel):
    """Schema for learning resource information."""
    id: str
    title: str
    platform: str
    url: str
    resource_type: str
    difficulty_level: str
    estimated_duration_hours: int
    is_free: bool
    rating: Optional[float] = None


class WeeklyPlan(BaseModel):
    """Schema for weekly learning plan."""
    week_number: int
    title: str
    skills_to_learn: List[str]
    resources: List[LearningResourceInfo]
    practice_tasks: List[str]
    checkpoint: str
    estimated_hours: int


class ProjectMilestone(BaseModel):
    """Schema for project milestone."""
    week: int
    title: str
    description: str
    skills_demonstrated: List[str]
    estimated_time_hours: int
    difficulty: str


class LearningRoadmapRequest(BaseModel):
    """Request schema for learning roadmap generation."""
    career_path_id: str
    weekly_hours: int = Field(default=10, ge=5, le=40, description="Hours student can dedicate per week")


class LearningRoadmapResponse(BaseModel):
    """Response schema for learning roadmap."""
    roadmap_id: str
    career_path_name: str
    total_weeks: int
    total_hours: int
    estimated_completion_date: str  # ISO date
    weeks: List[WeeklyPlan]
    milestones: List[ProjectMilestone]
    skill_gaps_addressed: List[str]
    generated_at: str

