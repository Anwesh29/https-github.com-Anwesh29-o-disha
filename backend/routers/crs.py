"""Router for Career Readiness Score endpoints"""
import logging
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime

from database import get_db
from models import Student, CRSHistory
from schemas.crs import CRSResponse, CRSTrendResponse, CRSComponentBreakdown, CRSHistoryItem
from core.deps import get_current_student
from services import RedisClient, CRSCalculator
from tasks import calculate_crs_task


logger = logging.getLogger(__name__)

# Initialize router
router = APIRouter(prefix="/api/students", tags=["Career Readiness Score"])

# Initialize services
redis_client = RedisClient()
crs_calculator = CRSCalculator()


def _transform_to_component_breakdown(
    score: float, 
    max_score: float, 
    breakdown_data: dict
) -> CRSComponentBreakdown:
    """Transform calculator breakdown data to CRSComponentBreakdown schema"""
    percentage = (score / max_score * 100) if max_score > 0 else 0
    return CRSComponentBreakdown(
        score=score,
        max_score=max_score,
        percentage=round(percentage, 2),
        metrics=breakdown_data.get("metrics", {}),
        explanation=breakdown_data.get("explanation", ""),
        suggestions=breakdown_data.get("suggestions", [])
    )


def _transform_crs_data_to_response(crs_data: dict, cached: bool = False) -> CRSResponse:
    """Transform CRS calculator data to CRSResponse schema"""
    breakdown = crs_data.get("breakdown", {})
    
    return CRSResponse(
        overall_score=crs_data["overall_score"],
        technical_skills=_transform_to_component_breakdown(
            crs_data["technical_skills_score"],
            crs_calculator.TECHNICAL_SKILLS_WEIGHT,
            breakdown.get("technical_skills", {})
        ),
        academic=_transform_to_component_breakdown(
            crs_data["academic_score"],
            crs_calculator.ACADEMIC_WEIGHT,
            breakdown.get("academic", {})
        ),
        soft_skills=_transform_to_component_breakdown(
            crs_data["soft_skills_score"],
            crs_calculator.SOFT_SKILLS_WEIGHT,
            breakdown.get("soft_skills", {})
        ),
        industry_alignment=_transform_to_component_breakdown(
            crs_data["industry_alignment_score"],
            crs_calculator.INDUSTRY_ALIGNMENT_WEIGHT,
            breakdown.get("industry_alignment", {})
        ),
        profile_quality=_transform_to_component_breakdown(
            crs_data["profile_quality_score"],
            crs_calculator.PROFILE_QUALITY_WEIGHT,
            breakdown.get("profile_quality", {})
        ),
        calculated_at=crs_data["calculated_at"],
        cached=cached
    )


@router.get("/me/career-readiness-score", response_model=CRSResponse)
async def get_my_crs(
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
    force_recalculate: bool = Query(False, description="Force fresh calculation bypassing cache")
) -> CRSResponse:
    """
    Get Career Readiness Score for the current student
    
    - Checks Redis cache first for quick response
    - Falls back to synchronous calculation if not cached
    - Enqueues background task to update database
    """
    cache_key = f"crs:{current_student.id}"
    
    # Check cache first (unless force recalculate)
    if not force_recalculate:
        cached_data = await redis_client.get(cache_key)
        if cached_data:
            logger.info(f"Returning cached CRS for student {current_student.id}")
            return _transform_crs_data_to_response(cached_data, cached=True)
    
    # Calculate fresh CRS
    logger.info(f"Calculating fresh CRS for student {current_student.id}")
    crs_data = crs_calculator.calculate_crs(current_student)
    
    # Cache the result
    await redis_client.set(cache_key, crs_data, ttl=3600)
    
    # Enqueue background task to update database
    calculate_crs_task.delay(current_student.id)
    
    return _transform_crs_data_to_response(crs_data, cached=False)


@router.get("/{student_id}/career-readiness-score", response_model=CRSResponse)
async def get_student_crs(
    student_id: str,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
    force_recalculate: bool = Query(False, description="Force fresh calculation bypassing cache")
) -> CRSResponse:
    """
    Get Career Readiness Score for a specific student
    
    - Students can only access their own CRS
    - Permission check prevents unauthorized access
    """
    # Permission check
    if current_student.id != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only access your own Career Readiness Score"
        )
    
    # Use the same logic as get_my_crs
    cache_key = f"crs:{student_id}"
    
    if not force_recalculate:
        cached_data = await redis_client.get(cache_key)
        if cached_data:
            return _transform_crs_data_to_response(cached_data, cached=True)
    
    # Load student if needed
    if current_student.id != student_id:
        from sqlalchemy.orm import selectinload
        stmt = (
            select(Student)
            .where(Student.id == student_id)
            .options(
                selectinload(Student.skills),
                selectinload(Student.certifications),
                selectinload(Student.projects)
            )
        )
        result = await db.execute(stmt)
        student = result.scalar_one_or_none()
        if not student:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Student not found"
            )
    else:
        student = current_student
    
    crs_data = crs_calculator.calculate_crs(student)
    await redis_client.set(cache_key, crs_data, ttl=3600)
    calculate_crs_task.delay(student_id)
    
    return _transform_crs_data_to_response(crs_data, cached=False)


@router.get("/me/career-readiness-score/trend", response_model=CRSTrendResponse)
async def get_crs_trend(
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
    limit: int = Query(10, ge=1, le=50, description="Number of historical records to return")
) -> CRSTrendResponse:
    """
    Get historical CRS trend for the current student
    
    - Returns up to 'limit' historical CRS records
    - Calculates trend (improving/declining/stable)
    - Shows change from previous calculation
    """
    # Query CRS history
    stmt = (
        select(CRSHistory)
        .where(CRSHistory.student_id == current_student.id)
        .order_by(CRSHistory.calculated_at.desc())
        .limit(limit)
    )
    result = await db.execute(stmt)
    history_records = result.scalars().all()
    
    if not history_records:
        # No history yet, return current score from student model
        current_score = current_student.career_readiness_score or 0
        return CRSTrendResponse(
            current_score=current_score,
            history=[],
            trend="stable",
            change_from_previous=None
        )
    
    # Convert to history items
    history_items = [
        CRSHistoryItem.model_validate(record) for record in history_records
    ]
    
    current_score = history_items[0].overall_score
    
    # Calculate trend
    if len(history_items) >= 2:
        previous_score = history_items[1].overall_score
        change = current_score - previous_score
        
        if change > 2:
            trend = "improving"
        elif change < -2:
            trend = "declining"
        else:
            trend = "stable"
    else:
        change = None
        trend = "stable"
    
    return CRSTrendResponse(
        current_score=current_score,
        history=history_items,
        trend=trend,
        change_from_previous=change
    )


@router.post("/me/career-readiness-score/recalculate")
async def trigger_crs_recalculation(
    current_student: Student = Depends(get_current_student)
) -> dict:
    """
    Manually trigger CRS recalculation
    
    - Invalidates cache
    - Enqueues Celery task for background calculation
    - Returns task ID for tracking
    """
    cache_key = f"crs:{current_student.id}"
    
    # Invalidate cache
    await redis_client.delete(cache_key)
    
    # Enqueue Celery task with high priority
    task = calculate_crs_task.apply_async(
        args=[current_student.id],
        priority=9  # Higher priority for manual recalculations
    )
    
    logger.info(f"Triggered CRS recalculation for student {current_student.id}, task_id: {task.id}")
    
    return {
        "message": "CRS recalculation triggered successfully",
        "task_id": task.id,
        "status": "processing"
    }

