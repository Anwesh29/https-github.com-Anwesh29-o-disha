"""
Pydantic schemas for Job-Student Matching endpoints
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime


class MatchComponentBreakdown(BaseModel):
    """Breakdown of a single matching component"""
    component_name: str = Field(..., description="Name of the component (e.g., 'Skill Matching')")
    score: float = Field(..., description="Component score")
    max_score: float = Field(..., description="Maximum possible score for this component")
    percentage: float = Field(..., description="Percentage of max score achieved")
    details: Dict = Field(default_factory=dict, description="Component-specific metrics")


class MatchExplanation(BaseModel):
    """Detailed explanation of match score"""
    overall_match_level: str = Field(..., description="Excellent, Very Good, Good, Fair, or Low")
    match_score: int = Field(..., ge=0, le=100, description="Overall match score (0-100)")
    components: List[MatchComponentBreakdown] = Field(..., description="Breakdown of all 5 components")
    strengths: List[str] = Field(..., description="Top strengths in the match")
    areas_for_improvement: List[str] = Field(..., description="Areas to improve")
    recommendation: str = Field(..., description="Overall recommendation text")


class StudentJobMatchRequest(BaseModel):
    """Request schema for student job matching"""
    job_id: Optional[str] = Field(None, description="Specific job to match against (if None, match against all active jobs)")
    top_k: int = Field(default=10, ge=1, le=50, description="Number of top matches to return")


class JobMatchResult(BaseModel):
    """Single job match result for a student"""
    job_id: str
    job_title: str
    company_name: str
    match_score: int = Field(..., ge=0, le=100, description="Overall match score (0-100)")
    rank: int = Field(..., ge=1, description="Rank in the list (1 = best match)")
    explanation: MatchExplanation = Field(..., description="Detailed match breakdown")
    job_details: Optional[Dict] = Field(default=None, description="Nested job information")


class StudentJobMatchResponse(BaseModel):
    """Response schema for student job matching"""
    matches: List[JobMatchResult] = Field(..., description="Top matching jobs for the student")
    total_jobs_analyzed: int = Field(..., description="Total number of jobs analyzed")
    generated_at: str = Field(..., description="ISO timestamp when results were generated")
    cached: bool = Field(default=False, description="Whether results were served from cache")


class JobCandidatesRequest(BaseModel):
    """Request schema for job candidates matching"""
    job_id: str = Field(..., description="Job ID to find candidates for")
    student_filters: Optional[Dict] = Field(
        default=None,
        description="Filters like min_cgpa, required_skills, min_crs"
    )
    top_k: int = Field(default=20, ge=1, le=100, description="Number of top candidates to return")


class CandidateMatchResult(BaseModel):
    """Single candidate match result for a job"""
    student_id: str
    student_name: str = Field(..., description="Full name")
    student_branch: Optional[str] = Field(None, description="Branch/Major")
    student_year: Optional[int] = Field(None, description="Current year")
    student_cgpa: Optional[float] = Field(None, description="CGPA")
    career_readiness_score: Optional[int] = Field(None, description="CRS")
    match_score: int = Field(..., ge=0, le=100, description="Overall match score (0-100)")
    rank: int = Field(..., ge=1, description="Rank in the list (1 = best match)")
    explanation: MatchExplanation = Field(..., description="Detailed match breakdown")
    top_skills: List[Dict] = Field(default_factory=list, description="Top 5 skills with proficiency")
    has_applied: bool = Field(..., description="Whether student has already applied to this job")


class JobCandidatesResponse(BaseModel):
    """Response schema for job candidates matching"""
    candidates: List[CandidateMatchResult] = Field(..., description="Top matching candidates")
    total_candidates_analyzed: int = Field(..., description="Total number of candidates analyzed")
    generated_at: str = Field(..., description="ISO timestamp when results were generated")
    cached: bool = Field(default=False, description="Whether results were served from cache")


class ExplainMatchRequest(BaseModel):
    """Request schema for match explanation"""
    student_id: str = Field(..., description="Student ID")
    job_id: str = Field(..., description="Job ID")


class ExplainMatchResponse(BaseModel):
    """Response schema for match explanation"""
    student_name: str
    job_title: str
    match_score: int = Field(..., ge=0, le=100)
    explanation: MatchExplanation = Field(..., description="Detailed component-wise breakdown")
    generated_at: str = Field(..., description="ISO timestamp")

