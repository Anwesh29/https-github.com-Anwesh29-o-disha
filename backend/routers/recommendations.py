"""
Recommendations router for career path recommendation endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import logging
from datetime import datetime

from database import get_db
from models.student import Student
from models.career_path import CareerPath
from models.learning_roadmap import LearningRoadmap
from schemas.recommendation import (
    CareerRecommendationsRequest,
    CareerRecommendationsResponse,
    CareerRecommendation,
    CareerPathInfo,
    RecommendationExplanation
)
from schemas.learning import (
    SkillGapAnalysisRequest,
    SkillGapAnalysisResponse,
    SkillGapItem,
    SkillStrength,
    LearningRoadmapRequest,
    LearningRoadmapResponse,
    WeeklyPlan,
    ProjectMilestone,
    LearningResourceInfo
)
from core.deps import get_current_student
from services.recommendation_service import RecommendationService
from services.redis_client import RedisClient
from services.skill_gap_analyzer import SkillGapAnalyzer
from services.learning_roadmap_generator import LearningRoadmapGenerator
import uuid


logger = logging.getLogger(__name__)

# Initialize router
router = APIRouter(prefix="/api/recommendations", tags=["Career Recommendations"])

# Initialize Redis client (this is stateless, so module-level is fine)
redis_client = RedisClient()

# Initialize skill gap analyzer and roadmap generator
skill_gap_analyzer = SkillGapAnalyzer()
roadmap_generator = LearningRoadmapGenerator()


def get_recommendation_service(request: Request) -> RecommendationService:
    """Dependency to get the preloaded recommendation service from app state"""
    if not hasattr(request.app.state, 'recommendation_service'):
        logger.error("Recommendation service not available in app state")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Recommendation service not available. Please contact administrator."
        )
    return request.app.state.recommendation_service


async def log_recommendation_request(student_id: str, recommended_career_ids: list):
    """Background task to log recommendation requests for analytics"""
    logger.info(f"Student {student_id} received recommendations: {recommended_career_ids}")


@router.post("/career-paths", response_model=CareerRecommendationsResponse)
async def get_career_recommendations(
    request_data: CareerRecommendationsRequest = CareerRecommendationsRequest(),
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
    background_tasks: BackgroundTasks = BackgroundTasks(),
    recommendation_service: RecommendationService = Depends(get_recommendation_service)
) -> CareerRecommendationsResponse:
    """
    Get personalized career path recommendations for the current student.
    
    Returns top K career paths with match scores and explanations.
    Results are cached for 24 hours and invalidated when profile changes.
    """
    try:
        # Check Redis cache first
        cache_key = f"recommendations:{current_student.id}:{request_data.top_k}"
        cached_data = await redis_client.get(cache_key)
        
        if cached_data:
            try:
                # RedisClient.get() already deserializes JSON, no need for json.loads()
                # Set cached flag to True for cache hits
                cached_data["cached"] = True
                logger.info(f"Returning cached recommendations for student {current_student.id}")
                return CareerRecommendationsResponse(**cached_data)
            except Exception as e:
                logger.warning(f"Error parsing cached data: {e}")
        
        # Load all active career paths
        stmt = select(CareerPath).where(CareerPath.is_active == True)
        result = await db.execute(stmt)
        career_paths = result.scalars().all()
        
        if not career_paths:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Career paths not available. Please contact administrator."
            )
        
        logger.info(f"Generating recommendations for student {current_student.id} from {len(career_paths)} career paths")
        
        # Generate recommendations
        recommendations = await recommendation_service.get_recommendations(
            current_student,
            career_paths,
            top_k=request_data.top_k
        )
        
        if not recommendations:
            logger.warning(f"No recommendations generated for student {current_student.id}")
            # Return empty response with appropriate message
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Recommendation service temporarily unavailable. Please try again later."
            )
        
        # Transform to response schema
        career_recommendations = []
        for rec in recommendations:
            career_path_info = CareerPathInfo(
                id=rec['career_path_id'],
                name=rec['name'],
                category=rec.get('category'),
                description=rec.get('description'),
                avg_salary_range=rec.get('avg_salary_range', 'Not specified'),
                job_count_estimate=rec.get('job_count_estimate'),
                growth_rate=rec.get('growth_rate')
            )
            
            explanation = RecommendationExplanation(
                why_recommended=rec['explanation']['why_recommended'],
                matching_skills=rec['explanation'].get('matching_skills', []),
                skill_gaps=rec['explanation'].get('skill_gaps', []),
                gap_severity=rec['explanation']['gap_severity'],
                estimated_time_to_ready=rec['explanation']['estimated_time_to_ready'],
                cluster_insight=rec['explanation'].get('cluster_insight')
            )
            
            career_recommendation = CareerRecommendation(
                career_path=career_path_info,
                match_score=rec['match_score'],
                rank=rec['rank'],
                explanation=explanation
            )
            career_recommendations.append(career_recommendation)
        
        # Create response
        response = CareerRecommendationsResponse(
            recommendations=career_recommendations,
            total_careers_analyzed=len(career_paths),
            generated_at=datetime.utcnow().isoformat(),
            cached=False,
            model_version=recommendation_service.get_model_version()
        )
        
        # Cache results for 24 hours
        cache_ttl = 86400  # 24 hours in seconds
        await redis_client.set(
            cache_key,
            response.model_dump(mode='json'),
            ttl=cache_ttl
        )
        
        # Add background task for analytics
        recommended_career_ids = [rec['career_path_id'] for rec in recommendations]
        background_tasks.add_task(log_recommendation_request, current_student.id, recommended_career_ids)
        
        logger.info(f"Successfully generated {len(career_recommendations)} recommendations for student {current_student.id}")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating recommendations: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while generating recommendations. Please try again later."
        )


@router.get("/career-paths", response_model=CareerRecommendationsResponse)
async def get_career_recommendations_get(
    top_k: int = 3,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
    background_tasks: BackgroundTasks = BackgroundTasks(),
    recommendation_service: RecommendationService = Depends(get_recommendation_service)
) -> CareerRecommendationsResponse:
    """
    Get personalized career path recommendations (GET version).
    
    This is an alternative endpoint that uses query parameters instead of request body.
    """
    request_data = CareerRecommendationsRequest(top_k=top_k)
    return await get_career_recommendations(request_data, current_student, db, background_tasks, recommendation_service)


@router.post("/skill-gaps", response_model=SkillGapAnalysisResponse)
async def analyze_skill_gaps(
    request_data: SkillGapAnalysisRequest,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
) -> SkillGapAnalysisResponse:
    """
    Analyze skill gaps between student profile and target career path.
    
    Returns detailed analysis with prioritized skill gaps, matching skills,
    and estimated learning time. Results are cached for 24 hours.
    """
    try:
        # Check Redis cache first
        cache_key = f"skill_gaps:{current_student.id}:{request_data.career_path_id}"
        cached_data = await redis_client.get(cache_key)
        
        if cached_data:
            try:
                # RedisClient.get() already deserializes JSON, no need for json.loads()
                logger.info(f"Returning cached skill gap analysis for student {current_student.id}")
                return SkillGapAnalysisResponse(**cached_data)
            except Exception as e:
                logger.warning(f"Error parsing cached skill gap data: {e}")
        
        # Load career path from database
        stmt = select(CareerPath).where(CareerPath.id == request_data.career_path_id)
        result = await db.execute(stmt)
        career_path = result.scalar_one_or_none()
        
        if not career_path:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Career path with ID {request_data.career_path_id} not found"
            )
        
        logger.info(f"Analyzing skill gaps for student {current_student.id} and career {career_path.name}")
        
        # Perform skill gap analysis
        gap_analysis = skill_gap_analyzer.analyze_gaps(current_student, career_path)
        
        # Transform to response schema
        skill_gaps = [SkillGapItem(**gap) for gap in gap_analysis["skill_gaps"]]
        strengths = [SkillStrength(**strength) for strength in gap_analysis["strengths"]]
        
        response = SkillGapAnalysisResponse(
            career_path_name=career_path.name,
            total_required_skills=gap_analysis["total_required_skills"],
            matching_skills_count=gap_analysis["matching_skills_count"],
            missing_required_count=gap_analysis["missing_required_count"],
            missing_preferred_count=gap_analysis["missing_preferred_count"],
            match_percentage=gap_analysis["match_percentage"],
            overall_readiness=gap_analysis["overall_readiness"],
            skill_gaps=skill_gaps,
            strengths=strengths,
            estimated_total_hours=gap_analysis["estimated_total_hours"],
            generated_at=datetime.utcnow().isoformat()
        )
        
        # Cache results for 24 hours
        cache_ttl = 86400
        await redis_client.set(
            cache_key,
            response.model_dump(mode='json'),
            ttl=cache_ttl
        )
        
        logger.info(f"Successfully analyzed skill gaps for student {current_student.id}")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing skill gaps: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while analyzing skill gaps. Please try again later."
        )


@router.post("/learning-roadmap", response_model=LearningRoadmapResponse)
async def generate_learning_roadmap(
    request_data: LearningRoadmapRequest,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
    background_tasks: BackgroundTasks = BackgroundTasks()
) -> LearningRoadmapResponse:
    """
    Generate a personalized week-by-week learning roadmap to bridge skill gaps.
    
    Returns complete roadmap with curated resources, practice tasks, checkpoints,
    and project milestones. Results are cached for 24 hours.
    """
    try:
        # Check Redis cache first
        cache_key = f"roadmap:{current_student.id}:{request_data.career_path_id}:{request_data.weekly_hours}"
        cached_data = await redis_client.get(cache_key)
        
        if cached_data:
            try:
                # RedisClient.get() already deserializes JSON, no need for json.loads()
                logger.info(f"Returning cached learning roadmap for student {current_student.id}")
                return LearningRoadmapResponse(**cached_data)
            except Exception as e:
                logger.warning(f"Error parsing cached roadmap data: {e}")
        
        # Load career path from database
        stmt = select(CareerPath).where(CareerPath.id == request_data.career_path_id)
        result = await db.execute(stmt)
        career_path = result.scalar_one_or_none()
        
        if not career_path:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Career path with ID {request_data.career_path_id} not found"
            )
        
        logger.info(f"Generating learning roadmap for student {current_student.id} targeting {career_path.name}")
        
        # First, analyze skill gaps
        gap_analysis = skill_gap_analyzer.analyze_gaps(current_student, career_path)
        prioritized_gaps = gap_analysis["skill_gaps"]
        
        # Generate roadmap
        roadmap_data = await roadmap_generator.generate_roadmap(
            current_student,
            career_path,
            prioritized_gaps,
            db,
            weekly_hours=request_data.weekly_hours
        )
        
        # Create LearningRoadmap database record
        roadmap_id = str(uuid.uuid4())
        learning_roadmap = LearningRoadmap(
            id=roadmap_id,
            student_id=current_student.id,
            career_path_id=career_path.id,
            target_role=career_path.name,
            total_weeks=roadmap_data["total_weeks"],
            skill_gaps=prioritized_gaps,
            roadmap_data=roadmap_data,
            completion_percentage=0,
            status="active"
        )
        
        db.add(learning_roadmap)
        await db.commit()
        await db.refresh(learning_roadmap)
        
        # Transform to response schema
        weeks = []
        for week_data in roadmap_data["weeks"]:
            resources = [LearningResourceInfo(**res) for res in week_data["resources"]]
            week = WeeklyPlan(
                week_number=week_data["week_number"],
                title=week_data["title"],
                skills_to_learn=week_data["skills_to_learn"],
                resources=resources,
                practice_tasks=week_data["practice_tasks"],
                checkpoint=week_data["checkpoint"],
                estimated_hours=week_data["estimated_hours"]
            )
            weeks.append(week)
        
        milestones = [ProjectMilestone(**ms) for ms in roadmap_data["milestones"]]
        
        response = LearningRoadmapResponse(
            roadmap_id=roadmap_id,
            career_path_name=career_path.name,
            total_weeks=roadmap_data["total_weeks"],
            total_hours=roadmap_data["total_hours"],
            estimated_completion_date=roadmap_data["estimated_completion_date"],
            weeks=weeks,
            milestones=milestones,
            skill_gaps_addressed=roadmap_data["skill_gaps_addressed"],
            generated_at=datetime.utcnow().isoformat()
        )
        
        # Cache results for 24 hours
        cache_ttl = 86400
        await redis_client.set(
            cache_key,
            response.model_dump(mode='json'),
            ttl=cache_ttl
        )
        
        # Background task for logging
        background_tasks.add_task(
            log_recommendation_request,
            current_student.id,
            [career_path.id]
        )
        
        logger.info(f"Successfully generated learning roadmap for student {current_student.id}")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating learning roadmap: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while generating learning roadmap. Please try again later."
        )

