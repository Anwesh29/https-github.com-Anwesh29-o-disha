"""
Pydantic schemas for predictive analytics endpoints.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime


class SalaryPredictionRequest(BaseModel):
    """Request schema for salary prediction"""
    include_confidence: bool = Field(
        default=True,
        description="Include confidence interval in response"
    )


class SalaryPredictionResponse(BaseModel):
    """Response schema for salary prediction"""
    predicted_salary: float = Field(..., description="Predicted annual salary in LPA")
    confidence_lower: Optional[float] = Field(
        None,
        description="Lower bound of 95% confidence interval"
    )
    confidence_upper: Optional[float] = Field(
        None,
        description="Upper bound of 95% confidence interval"
    )
    confidence_interval: Optional[str] = Field(
        None,
        description="Formatted confidence interval (e.g., '4.2-6.8 LPA')"
    )
    factors: Dict = Field(..., description="Key factors influencing prediction")
    top_influencing_features: List[Dict] = Field(
        default=[],
        description="Top features with their contributions"
    )
    generated_at: str = Field(
        default_factory=lambda: datetime.utcnow().isoformat(),
        description="Timestamp when prediction was generated"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "predicted_salary": 5.2,
                "confidence_lower": 4.5,
                "confidence_upper": 5.9,
                "confidence_interval": "4.5-5.9 LPA",
                "factors": {
                    "cgpa": 7.8,
                    "skill_count": 10,
                    "crs": 75
                },
                "top_influencing_features": [
                    {"feature": "career_readiness_score", "importance": 0.25},
                    {"feature": "skill_count", "importance": 0.20}
                ],
                "generated_at": "2025-10-20T10:30:00"
            }
        }


class PlacementProbabilityRequest(BaseModel):
    """Request schema for placement probability prediction"""
    pass  # No parameters needed, uses current student profile


class PlacementProbabilityResponse(BaseModel):
    """Response schema for placement probability prediction"""
    placement_probability: float = Field(
        ...,
        ge=0,
        le=1,
        description="Probability of placement (0-1)"
    )
    placement_percentage: int = Field(
        ...,
        ge=0,
        le=100,
        description="Probability as percentage"
    )
    confidence: float = Field(
        ...,
        ge=0,
        le=1,
        description="Confidence in prediction (0-1)"
    )
    prediction: str = Field(..., description="Likely, Uncertain, or Unlikely")
    factors: Dict = Field(..., description="Key factors influencing prediction")
    top_positive_factors: List[str] = Field(
        default=[],
        description="Factors increasing placement probability"
    )
    top_negative_factors: List[str] = Field(
        default=[],
        description="Factors decreasing placement probability"
    )
    recommendations: List[str] = Field(
        default=[],
        description="Actionable recommendations to improve probability"
    )
    generated_at: str = Field(
        default_factory=lambda: datetime.utcnow().isoformat(),
        description="Timestamp when prediction was generated"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "placement_probability": 0.73,
                "placement_percentage": 73,
                "confidence": 0.46,
                "prediction": "Likely",
                "factors": {
                    "cgpa": 7.8,
                    "skill_count": 10,
                    "crs": 75
                },
                "top_positive_factors": [
                    "High career readiness score (75)",
                    "Good CGPA (7.8)",
                    "Strong skill set (10 skills)"
                ],
                "top_negative_factors": [
                    "Limited projects (2)",
                    "No certifications"
                ],
                "recommendations": [
                    "Add 3 more skills to increase probability by 15%",
                    "Complete 1 certification to boost chances"
                ],
                "generated_at": "2025-10-20T10:30:00"
            }
        }


class SalaryWhatIfRequest(BaseModel):
    """Request schema for salary what-if analysis"""
    skill_additions: List[str] = Field(
        ...,
        min_items=1,
        max_items=10,
        description="Skills to add in what-if scenario"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "skill_additions": ["Docker", "AWS", "Kubernetes"]
            }
        }


class SalaryWhatIfResponse(BaseModel):
    """Response schema for salary what-if analysis"""
    base_salary: float = Field(..., description="Current predicted salary")
    predicted_salary: float = Field(
        ...,
        description="Predicted salary with added skills"
    )
    salary_increase: float = Field(..., description="Absolute increase in LPA")
    percentage_increase: float = Field(..., description="Percentage increase")
    skills_added: List[str] = Field(..., description="Skills that were added")
    recommendation: str = Field(
        ...,
        description="Interpretation of the what-if result"
    )
    generated_at: str = Field(
        default_factory=lambda: datetime.utcnow().isoformat(),
        description="Timestamp when prediction was generated"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "base_salary": 4.5,
                "predicted_salary": 5.8,
                "salary_increase": 1.3,
                "percentage_increase": 28.9,
                "skills_added": ["Docker", "AWS", "Kubernetes"],
                "recommendation": "Adding these skills could significantly boost your salary by ₹1.3 LPA (29%)",
                "generated_at": "2025-10-20T10:30:00"
            }
        }

