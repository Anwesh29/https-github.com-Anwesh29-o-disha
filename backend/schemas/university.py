"""
University Analytics Schemas

Pydantic models for university analytics dashboard endpoints.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime


class OverviewMetrics(BaseModel):
    """Schema for college-level overview metrics."""
    total_students: int
    placement_rate: float  # Percentage
    average_ctc: float  # In LPA
    median_ctc: Optional[float] = None
    highest_ctc: Optional[float] = None
    total_placements: int
    crs_distribution: Dict[str, int]  # CRS ranges as keys, counts as values
    branch_distribution: Dict[str, int]
    year_distribution: Dict[str, int]


class DepartmentMetrics(BaseModel):
    """Schema for department-specific metrics."""
    department_name: str
    total_students: int
    placement_rate: float
    average_ctc: float
    average_crs: float
    top_skills: List[Dict[str, Any]]  # skill_name, student_count, avg_proficiency
    skill_gaps: List[Dict[str, Any]]  # skill_name, gap_percentage, priority
    comparison_to_college: Dict[str, float]  # placement_rate_diff, ctc_diff, crs_diff


class SkillGapHeatmap(BaseModel):
    """Schema for skill gap heatmap analysis."""
    departments: List[str]
    skills: List[str]
    heatmap_data: List[List[float]]  # 2D matrix: departments × skills
    critical_gaps: List[Dict[str, Any]]  # department, skill, gap_percentage, students_affected


class AtRiskStudent(BaseModel):
    """Schema for at-risk student details."""
    student_id: str
    name: str
    branch: str
    year: int
    cgpa: float
    career_readiness_score: float
    placement_probability: float
    risk_level: str  # critical, high, medium
    key_weaknesses: List[str]
    recommended_interventions: List[str]


class InterventionRecommendation(BaseModel):
    """Schema for intervention recommendations."""
    intervention_type: str  # workshop, counseling, training, mentorship
    title: str
    description: str
    target_students: int  # Count of students who need this
    estimated_duration: str
    priority: str  # critical, high, medium, low
    estimated_impact: str  # Predicted improvement


class YearOverYearTrend(BaseModel):
    """Schema for year-over-year trend analysis."""
    year: int
    placement_rate: float
    average_ctc: float
    total_placements: int
    total_students: int
    change_from_previous: Optional[Dict[str, float]] = None  # placement_rate_change, ctc_change


class UniversityOverviewResponse(BaseModel):
    """Response schema for university overview analytics."""
    college_id: str
    college_name: str
    metrics: OverviewMetrics
    skill_gaps: SkillGapHeatmap
    at_risk_count: int
    trends: List[YearOverYearTrend]
    generated_at: str
    cached: bool = False


class DepartmentAnalyticsResponse(BaseModel):
    """Response schema for department analytics."""
    college_id: str
    department: str
    metrics: DepartmentMetrics
    at_risk_students: List[AtRiskStudent]
    interventions: List[InterventionRecommendation]
    generated_at: str
    cached: bool = False


class ReportExportRequest(BaseModel):
    """Request schema for report generation."""
    report_type: str = Field(pattern="^(overview|department|at_risk|trends)$")
    format: str = Field(pattern="^(pdf|excel)$")
    department: Optional[str] = None  # For department reports
    include_student_list: bool = False
    
    class Config:
        json_schema_extra = {
            "example": {
                "report_type": "overview",
                "format": "pdf",
                "include_student_list": False
            }
        }

