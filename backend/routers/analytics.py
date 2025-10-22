"""
Analytics router for application funnel metrics and engagement tracking.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from datetime import datetime, timedelta
from typing import List, Dict, Any
import logging

from database import get_db
from models import AnalyticsEvent, Application, Job
from schemas.application import ApplicationAnalytics
from core.deps import get_current_employer
from models.employer import Employer

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/jobs/{job_id}/funnel", response_model=ApplicationAnalytics)
async def get_job_funnel_analytics(
    job_id: str,
    current_employer: Employer = Depends(get_current_employer),
    db: AsyncSession = Depends(get_db)
) -> ApplicationAnalytics:
    """
    Get application funnel metrics for a specific job (employer only, must own job).
    """
    # Verify job exists and ownership
    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    if job.employer_id != current_employer.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to view analytics for this job"
        )
    
    # Get funnel metrics from analytics events
    funnel_stages = {}
    
    # Count job views
    try:
        result = await db.execute(
            select(func.count(AnalyticsEvent.id))
            .where(AnalyticsEvent.event_type == 'job_viewed')
            .where(AnalyticsEvent.event_data['job_id'].astext == job_id)
        )
        funnel_stages['views'] = result.scalar() or 0
    except Exception as e:
        logger.error(f"Failed to count job views: {e}")
        funnel_stages['views'] = 0
    
    # Count application started events
    try:
        result = await db.execute(
            select(func.count(AnalyticsEvent.id))
            .where(AnalyticsEvent.event_type == 'application_started')
            .where(AnalyticsEvent.event_data['job_id'].astext == job_id)
        )
        funnel_stages['started'] = result.scalar() or 0
    except Exception as e:
        logger.error(f"Failed to count applications started: {e}")
        funnel_stages['started'] = 0
    
    # Count cover letters generated
    try:
        result = await db.execute(
            select(func.count(AnalyticsEvent.id))
            .where(AnalyticsEvent.event_type == 'cover_letter_generated')
            .where(AnalyticsEvent.event_data['job_id'].astext == job_id)
        )
        funnel_stages['cover_letters'] = result.scalar() or 0
    except Exception as e:
        logger.error(f"Failed to count cover letters: {e}")
        funnel_stages['cover_letters'] = 0
    
    # Get status distribution from applications
    result = await db.execute(
        select(Application.status, func.count(Application.id))
        .where(Application.job_id == job_id)
        .group_by(Application.status)
    )
    status_distribution = {row[0]: row[1] for row in result}
    
    # Calculate total applications
    total_applications = sum(status_distribution.values())
    
    # Calculate average match score
    result = await db.execute(
        select(func.avg(Application.match_score))
        .where(Application.job_id == job_id)
        .where(Application.match_score.isnot(None))
    )
    avg_match_score = result.scalar()
    
    # Calculate conversion rates
    conversion_rates = {}
    if funnel_stages.get('views', 0) > 0:
        conversion_rates['view_to_apply'] = (total_applications / funnel_stages['views']) * 100
    
    if funnel_stages.get('started', 0) > 0:
        conversion_rates['start_to_submit'] = (total_applications / funnel_stages['started']) * 100
    
    # Calculate status-to-status conversion rates
    if status_distribution.get('applied', 0) > 0:
        shortlisted = status_distribution.get('shortlisted', 0) + status_distribution.get('interviewed', 0) + status_distribution.get('offered', 0)
        conversion_rates['applied_to_shortlisted'] = (shortlisted / status_distribution['applied']) * 100
    
    if status_distribution.get('shortlisted', 0) > 0:
        offered = status_distribution.get('offered', 0)
        conversion_rates['shortlisted_to_offered'] = (offered / status_distribution['shortlisted']) * 100
    
    return ApplicationAnalytics(
        job_id=job_id,
        total_applications=total_applications,
        status_distribution=status_distribution,
        avg_match_score=float(avg_match_score) if avg_match_score else None,
        conversion_rates=conversion_rates
    )


@router.get("/applications/{application_id}/timeline", response_model=List[Dict[str, Any]])
async def get_application_timeline(
    application_id: str,
    db: AsyncSession = Depends(get_db)
) -> List[Dict[str, Any]]:
    """
    Get detailed timeline of application events.
    """
    # Query analytics events related to this application
    result = await db.execute(
        select(AnalyticsEvent)
        .where(AnalyticsEvent.event_data['application_id'].astext == application_id)
        .order_by(AnalyticsEvent.created_at.asc())
    )
    events = result.scalars().all()
    
    # Build timeline
    timeline = []
    for event in events:
        timeline.append({
            'event_type': event.event_type,
            'event_data': event.event_data,
            'timestamp': event.created_at.isoformat(),
            'user_type': event.user_type
        })
    
    return timeline


@router.get("/employer/overview", response_model=Dict[str, Any])
async def get_employer_overview(
    current_employer: Employer = Depends(get_current_employer),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """
    Get aggregate analytics across all employer's jobs.
    """
    # Get all employer's jobs
    result = await db.execute(
        select(Job.id)
        .where(Job.employer_id == current_employer.id)
    )
    job_ids = [row[0] for row in result]
    
    if not job_ids:
        return {
            'total_applications': 0,
            'status_distribution': {},
            'avg_match_score': None,
            'top_jobs': []
        }
    
    # Get total applications across all jobs
    result = await db.execute(
        select(func.count(Application.id))
        .where(Application.job_id.in_(job_ids))
    )
    total_applications = result.scalar() or 0
    
    # Get status distribution across all jobs
    result = await db.execute(
        select(Application.status, func.count(Application.id))
        .where(Application.job_id.in_(job_ids))
        .group_by(Application.status)
    )
    status_distribution = {row[0]: row[1] for row in result}
    
    # Calculate average match score across all applications
    result = await db.execute(
        select(func.avg(Application.match_score))
        .where(Application.job_id.in_(job_ids))
        .where(Application.match_score.isnot(None))
    )
    avg_match_score = result.scalar()
    
    # Get top performing jobs (most applications and highest match scores)
    result = await db.execute(
        select(
            Job.id,
            Job.title,
            func.count(Application.id).label('app_count'),
            func.avg(Application.match_score).label('avg_score')
        )
        .join(Application, Application.job_id == Job.id)
        .where(Job.employer_id == current_employer.id)
        .group_by(Job.id, Job.title)
        .order_by(func.count(Application.id).desc())
        .limit(5)
    )
    
    top_jobs = []
    for row in result:
        top_jobs.append({
            'job_id': row[0],
            'job_title': row[1],
            'applications_count': row[2],
            'avg_match_score': float(row[3]) if row[3] else None
        })
    
    return {
        'total_applications': total_applications,
        'status_distribution': status_distribution,
        'avg_match_score': float(avg_match_score) if avg_match_score else None,
        'top_jobs': top_jobs
    }

