"""Router for Predictive Analytics endpoints"""
import logging
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
import json

from database import get_db
from models import Student
from schemas.prediction import (
    SalaryPredictionRequest,
    SalaryPredictionResponse,
    PlacementProbabilityRequest,
    PlacementProbabilityResponse,
    SalaryWhatIfRequest,
    SalaryWhatIfResponse
)
from core.deps import get_current_student
from services import RedisClient, PredictionService


logger = logging.getLogger(__name__)

# Initialize router
router = APIRouter(prefix="/api/predictions", tags=["Predictive Analytics"])

# Initialize services
redis_client = RedisClient()


def get_prediction_service(request: Request) -> PredictionService:
    """
    Dependency to get PredictionService from app state.
    
    Raises HTTPException if service not available.
    """
    if not hasattr(request.app.state, 'prediction_service'):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Prediction service not available"
        )
    return request.app.state.prediction_service


@router.post("/salary", response_model=SalaryPredictionResponse)
async def predict_salary(
    request: SalaryPredictionRequest,
    current_student: Student = Depends(get_current_student),
    prediction_service: PredictionService = Depends(get_prediction_service),
    db: AsyncSession = Depends(get_db)
):
    """
    Predict expected salary for the authenticated student based on their profile.
    
    Returns predicted salary with confidence interval and influencing factors.
    Results are cached for 1 hour.
    """
    try:
        # Check cache
        cache_key = f"prediction:salary:{current_student.id}"
        cached_data = await redis_client.get(cache_key)
        
        if cached_data:
            logger.info(f"Returning cached salary prediction for student {current_student.id}")
            cached_result = json.loads(cached_data)
            return SalaryPredictionResponse(**cached_result)
        
        # Generate prediction
        logger.info(f"Generating salary prediction for student {current_student.id}")
        
        prediction_result = await prediction_service.predict_salary(
            current_student,
            include_confidence=request.include_confidence
        )
        
        # Get feature importance from model
        top_features = []
        if prediction_service.salary_model_loaded:
            feature_importances = prediction_service.salary_predictor.get_feature_importance(top_k=5)
            top_features = [
                {"feature": feature, "importance": float(importance)}
                for feature, importance in feature_importances
            ]
        
        # Build response
        response_data = {
            "predicted_salary": prediction_result["predicted_salary"],
            "confidence_lower": prediction_result.get("confidence_lower"),
            "confidence_upper": prediction_result.get("confidence_upper"),
            "confidence_interval": prediction_result.get("confidence_interval"),
            "factors": {
                "cgpa": current_student.cgpa if current_student.cgpa else 0,
                "skill_count": len(current_student.skills) if current_student.skills else 0,
                "career_readiness_score": current_student.career_readiness_score if current_student.career_readiness_score else 0,
                "certification_count": len(current_student.certifications) if current_student.certifications else 0,
                "project_count": len(current_student.projects) if current_student.projects else 0
            },
            "top_influencing_features": top_features,
            "generated_at": datetime.utcnow().isoformat()
        }
        
        # Cache result for 1 hour
        await redis_client.set(cache_key, json.dumps(response_data), ttl=3600)
        
        return SalaryPredictionResponse(**response_data)
        
    except ValueError as e:
        logger.error(f"Salary prediction error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Salary prediction service error: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error in salary prediction: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while predicting salary"
        )


@router.post("/placement-probability", response_model=PlacementProbabilityResponse)
async def predict_placement_probability(
    current_student: Student = Depends(get_current_student),
    prediction_service: PredictionService = Depends(get_prediction_service),
    db: AsyncSession = Depends(get_db),
    request: PlacementProbabilityRequest = PlacementProbabilityRequest()
):
    """
    Predict placement probability for the authenticated student.
    
    Returns probability score, confidence, and actionable recommendations.
    Results are cached for 1 hour.
    """
    try:
        # Check cache
        cache_key = f"prediction:placement:{current_student.id}"
        cached_data = await redis_client.get(cache_key)
        
        if cached_data:
            logger.info(f"Returning cached placement probability for student {current_student.id}")
            cached_result = json.loads(cached_data)
            return PlacementProbabilityResponse(**cached_result)
        
        # Generate prediction
        logger.info(f"Generating placement probability for student {current_student.id}")
        
        prediction_result = await prediction_service.predict_placement_probability(current_student)
        
        # Get feature coefficients to identify positive/negative factors
        positive_factors = []
        negative_factors = []
        recommendations = []
        
        if prediction_service.placement_model_loaded:
            coefficients = prediction_service.placement_predictor.get_feature_coefficients(top_k=5)
            
            # Build positive factors descriptions
            for feature, coef in coefficients.get('positive_factors', [])[:3]:
                if 'cgpa' in feature.lower():
                    positive_factors.append(f"Good CGPA ({current_student.cgpa:.1f})")
                elif 'skill' in feature.lower():
                    skill_count = len(current_student.skills) if current_student.skills else 0
                    positive_factors.append(f"Strong skill set ({skill_count} skills)")
                elif 'crs' in feature.lower() or 'career' in feature.lower():
                    crs = current_student.career_readiness_score if current_student.career_readiness_score else 0
                    positive_factors.append(f"High career readiness score ({crs})")
                else:
                    positive_factors.append(feature.replace('_', ' ').title())
            
            # Build negative factors and recommendations
            for feature, coef in coefficients.get('negative_factors', [])[:3]:
                if 'project' in feature.lower():
                    project_count = len(current_student.projects) if current_student.projects else 0
                    negative_factors.append(f"Limited projects ({project_count})")
                    if project_count < 3:
                        recommendations.append("Add 1-2 more projects to increase probability by 10-15%")
                elif 'certification' in feature.lower():
                    cert_count = len(current_student.certifications) if current_student.certifications else 0
                    negative_factors.append(f"Few certifications ({cert_count})")
                    if cert_count < 2:
                        recommendations.append("Complete 1-2 certifications to boost chances")
                elif 'skill' in feature.lower():
                    skill_count = len(current_student.skills) if current_student.skills else 0
                    if skill_count < 8:
                        negative_factors.append(f"Limited skills ({skill_count})")
                        recommendations.append("Add 3-5 more skills to increase probability")
                else:
                    negative_factors.append(feature.replace('_', ' ').title())
        
        # Add general recommendations based on probability
        if prediction_result['placement_probability'] < 0.6:
            recommendations.append("Focus on improving your career readiness score (CRS)")
            if current_student.cgpa and current_student.cgpa < 7.0:
                recommendations.append("Work on improving your CGPA to at least 7.0")
        
        # Build response
        response_data = {
            "placement_probability": prediction_result["placement_probability"],
            "placement_percentage": prediction_result["placement_percentage"],
            "confidence": prediction_result["confidence"],
            "prediction": prediction_result["prediction"],
            "factors": {
                "cgpa": current_student.cgpa if current_student.cgpa else 0,
                "skill_count": len(current_student.skills) if current_student.skills else 0,
                "career_readiness_score": current_student.career_readiness_score if current_student.career_readiness_score else 0,
                "certification_count": len(current_student.certifications) if current_student.certifications else 0,
                "project_count": len(current_student.projects) if current_student.projects else 0
            },
            "top_positive_factors": positive_factors,
            "top_negative_factors": negative_factors,
            "recommendations": recommendations,
            "generated_at": datetime.utcnow().isoformat()
        }
        
        # Cache result for 1 hour
        await redis_client.set(cache_key, json.dumps(response_data), ttl=3600)
        
        return PlacementProbabilityResponse(**response_data)
        
    except ValueError as e:
        logger.error(f"Placement probability prediction error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Placement prediction service error: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error in placement probability prediction: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while predicting placement probability"
        )


@router.post("/salary/what-if", response_model=SalaryWhatIfResponse)
async def salary_what_if_analysis(
    request: SalaryWhatIfRequest,
    current_student: Student = Depends(get_current_student),
    prediction_service: PredictionService = Depends(get_prediction_service),
    db: AsyncSession = Depends(get_db)
):
    """
    Perform what-if analysis on salary prediction.
    
    Shows how adding specific skills would impact predicted salary.
    Not cached as it's a dynamic scenario analysis.
    """
    try:
        logger.info(f"Performing what-if analysis for student {current_student.id} with skills: {request.skill_additions}")
        
        # Perform what-if analysis
        result = await prediction_service.predict_salary_what_if(
            current_student,
            request.skill_additions
        )
        
        # Generate recommendation text
        increase = result["salary_increase"]
        percentage = result["percentage_increase"]
        
        if increase >= 1.0:
            recommendation = f"Adding these skills could significantly boost your salary by ₹{increase:.1f} LPA ({percentage:.1f}%)"
        elif increase >= 0.5:
            recommendation = f"Adding these skills could moderately increase your salary by ₹{increase:.1f} LPA ({percentage:.1f}%)"
        elif increase > 0:
            recommendation = f"Adding these skills could slightly increase your salary by ₹{increase:.1f} LPA ({percentage:.1f}%)"
        else:
            recommendation = "These skills may have minimal impact on your predicted salary. Consider other high-value skills."
        
        response_data = {
            "base_salary": result["base_salary"],
            "predicted_salary": result["predicted_salary"],
            "salary_increase": result["salary_increase"],
            "percentage_increase": result["percentage_increase"],
            "skills_added": result["skills_added"],
            "recommendation": recommendation,
            "generated_at": datetime.utcnow().isoformat()
        }
        
        return SalaryWhatIfResponse(**response_data)
        
    except ValueError as e:
        logger.error(f"What-if analysis error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"What-if analysis service error: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error in what-if analysis: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while performing what-if analysis"
        )

