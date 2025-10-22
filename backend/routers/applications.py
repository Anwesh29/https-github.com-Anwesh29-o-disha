"""
Applications router for job application submission and management.
"""

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, desc
from sqlalchemy.orm import selectinload
from datetime import datetime
import logging
from typing import List, Optional

from database import get_db
from models import Application, Job, Student, Employer, ResumeVersion
from schemas.application import (
    ApplicationCreate,
    ApplicationResponse,
    ApplicationWithStudentResponse,
    MyApplicationResponse,
    GenerateCoverLetterRequest,
    GenerateCoverLetterResponse,
    ApplicationStatusUpdate,
)
from schemas.job import JobListResponse
from core.deps import get_current_student, get_current_employer
from services import (
    CoverLetterGenerator, 
    RedisClient, 
    MatchingService,
    EmailNotificationService,
    AnalyticsService
)


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/applications", tags=["Applications"])

# Initialize services
cover_letter_generator = CoverLetterGenerator()
redis_client = RedisClient()
matching_service = MatchingService()
email_service = EmailNotificationService()
analytics_service = AnalyticsService()
# Note: socket_service is NOT initialized here - it's accessed from request.app.state


async def invalidate_application_caches(student_id: str = None, job_id: str = None):
    """Invalidate application-related caches."""
    try:
        if student_id:
            await redis_client.delete(f"applications:student:{student_id}")
        if job_id:
            await redis_client.delete(f"applications:job:{job_id}")
            # Also invalidate job caches since applications_count changed
            await redis_client.delete(f"job:{job_id}")
            await redis_client.delete_pattern("jobs:list:*")
    except Exception as e:
        logger.error(f"Failed to invalidate application caches: {e}")


async def update_resume_version_metrics(
    db: AsyncSession,
    version_id: str,
    status: str,
    previous_status: str = None
):
    """
    Update resume version A/B testing metrics based on application status.
    
    Args:
        db: Database session
        version_id: Resume version ID
        status: Current application status
        previous_status: Previous status (for updates)
    """
    try:
        # Get resume version
        result = await db.execute(
            select(ResumeVersion).where(ResumeVersion.id == version_id)
        )
        version = result.scalar_one_or_none()
        
        if not version:
            logger.warning(f"Resume version {version_id} not found for metrics update")
            return
        
        # Track status progression (avoid double-counting)
        if status == 'applied' and previous_status != 'applied':
            version.applications_count += 1
        
        # Increment response_count when moving to 'shortlisted' or 'screening' (considered employer responses)
        if status in ['shortlisted', 'screening'] and previous_status not in ['shortlisted', 'screening', 'interviewed', 'offered', 'accepted', 'rejected']:
            version.response_count += 1
        
        if status == 'interviewed' and previous_status not in ['interviewed', 'offered', 'accepted', 'rejected']:
            version.interview_count += 1
        
        # Calculate success rate (as ratio 0-1, not percentage)
        if version.applications_count > 0:
            # Success = interviews + offers + accepted
            success_count = version.interview_count
            version.success_rate = success_count / version.applications_count
        
        await db.commit()
        logger.info(f"Updated resume version {version_id} metrics: {version.applications_count} apps, {version.response_count} responses, {version.interview_count} interviews")
        
    except Exception as e:
        logger.error(f"Failed to update resume version metrics: {e}")
        await db.rollback()


@router.post("", response_model=ApplicationResponse, status_code=status.HTTP_201_CREATED)
async def create_application(
    app_data: ApplicationCreate,
    background_tasks: BackgroundTasks,
    request: Request,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
) -> ApplicationResponse:
    """
    Apply to a job (student only).
    Optionally generates AI cover letter.
    Calculates match score for application ranking.
    """
    # Verify job exists and is active (load with relationships for matching)
    result = await db.execute(
        select(Job)
        .where(Job.id == app_data.job_id)
        .options(selectinload(Job.skills), selectinload(Job.employer))
    )
    job = result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    if job.status != 'active':
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This job is no longer accepting applications"
        )
    
    # Check for duplicate application
    dup_result = await db.execute(
        select(Application).where(
            and_(
                Application.student_id == current_student.id,
                Application.job_id == app_data.job_id
            )
        )
    )
    existing_app = dup_result.scalar_one_or_none()
    
    if existing_app:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already applied to this job"
        )
    
    # Generate cover letter if requested
    cover_letter = app_data.cover_letter
    
    if app_data.use_ai_cover_letter:
        try:
            cover_letter = await cover_letter_generator.generate_cover_letter(
                student=current_student,
                job=job,
                custom_notes=app_data.custom_notes
            )
        except Exception as e:
            logger.error(f"Cover letter generation failed: {e}")
            # Use provided cover letter or None
            cover_letter = app_data.cover_letter
    
    # Calculate match score for application ranking
    match_score = None
    try:
        match_score, _ = matching_service.calculate_match_score(current_student, job)
        logger.info(f"Calculated match score {match_score} for student {current_student.id} and job {job.id}")
    except Exception as e:
        logger.error(f"Match score calculation failed: {e}")
        # Continue without match score
    
    # Get student's primary resume version for A/B testing tracking
    resume_version_id = None
    try:
        result = await db.execute(
            select(ResumeVersion).where(
                ResumeVersion.student_id == current_student.id,
                ResumeVersion.is_primary == True
            )
        )
        primary_version = result.scalar_one_or_none()
        if primary_version:
            resume_version_id = str(primary_version.id)
    except Exception as e:
        logger.error(f"Failed to get primary resume version: {e}")
    
    # Create application
    application = Application(
        student_id=current_student.id,
        job_id=app_data.job_id,
        cover_letter=cover_letter,
        status='applied',
        match_score=match_score,
        resume_version=resume_version_id
    )
    
    db.add(application)
    
    # Increment job applications count
    job.applications_count += 1
    
    await db.commit()
    await db.refresh(application)
    
    # Update resume version metrics for A/B testing
    if resume_version_id:
        background_tasks.add_task(
            update_resume_version_metrics,
            db=db,
            version_id=resume_version_id,
            status='applied'
        )
    
    # Invalidate caches
    background_tasks.add_task(
        invalidate_application_caches,
        student_id=current_student.id,
        job_id=app_data.job_id
    )
    
    # Send email notification to employer via Celery (async, non-blocking)
    try:
        from tasks.notification_tasks import send_application_notification_task
        send_application_notification_task.delay(str(application.id), 'new_application')
    except Exception as e:
        logger.error(f"Failed to enqueue new application notification: {e}")
    
    # Emit real-time event to employer (async, non-blocking)
    try:
        socket_service = request.app.state.socket_service
        await socket_service.emit_new_application(
            employer_id=job.employer_id,
            application_data={
                'application_id': application.id,
                'job_id': job.id,
                'job_title': job.title,
                'student_id': current_student.id,
                'student_name': f"{current_student.first_name} {current_student.last_name}",
                'match_score': match_score or 0.0
            }
        )
    except Exception as e:
        logger.error(f"Failed to emit Socket.io event: {e}")
    
    # Track analytics event (async, non-blocking)
    try:
        await analytics_service.track_application_submitted(
            student_id=current_student.id,
            job_id=job.id,
            match_score=match_score or 0.0
        )
    except Exception as e:
        logger.error(f"Failed to track analytics event: {e}")
    
    return ApplicationResponse.model_validate(application)


@router.get("/me", response_model=List[MyApplicationResponse])
async def get_my_applications(
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
) -> List[MyApplicationResponse]:
    """
    Get student's application history with nested job details.
    """
    # Try cache
    cache_key = f"applications:student:{current_student.id}"
    try:
        cached = await redis_client.get(cache_key)
        if cached:
            return cached
    except Exception as e:
        logger.error(f"Cache retrieval failed: {e}")
    
    # Query applications with eager loaded job and employer
    result = await db.execute(
        select(Application)
        .options(
            selectinload(Application.job).selectinload(Job.employer)
        )
        .where(Application.student_id == current_student.id)
        .order_by(desc(Application.applied_at))
    )
    applications = result.scalars().all()
    
    # Build response with nested job details
    response_list = []
    for app in applications:
        job = app.job
        job_data = JobListResponse(
            id=job.id,
            title=job.title,
            job_type=job.job_type,
            location=job.location,
            remote_allowed=job.remote_allowed,
            salary_min=job.salary_min,
            salary_max=job.salary_max,
            applications_count=job.applications_count,
            created_at=job.created_at,
            employer_company_name=job.employer.company_name if job.employer else None
        )
        
        app_response = MyApplicationResponse(
            id=app.id,
            student_id=app.student_id,
            job_id=app.job_id,
            status=app.status,
            match_score=app.match_score,
            cover_letter=app.cover_letter,
            applied_at=app.applied_at,
            updated_at=app.updated_at,
            viewed_by_employer=app.viewed_by_employer,
            job=job_data
        )
        response_list.append(app_response)
    
    # Cache result (5 minutes TTL)
    try:
        await redis_client.set(cache_key, [app.model_dump() for app in response_list], ttl=300)
    except Exception as e:
        logger.error(f"Cache storage failed: {e}")
    
    return response_list


@router.get("/{application_id}", response_model=ApplicationResponse)
async def get_application(
    application_id: str,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
) -> ApplicationResponse:
    """
    Get application details (student view).
    """
    # Query application
    result = await db.execute(
        select(Application).where(Application.id == application_id)
    )
    application = result.scalar_one_or_none()
    
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )
    
    # Verify ownership
    if application.student_id != current_student.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to view this application"
        )
    
    return ApplicationResponse.model_validate(application)


@router.put("/{application_id}/status", response_model=ApplicationResponse)
async def update_application_status(
    application_id: str,
    status_update: ApplicationStatusUpdate,
    background_tasks: BackgroundTasks,
    request: Request,
    current_employer: Employer = Depends(get_current_employer),
    db: AsyncSession = Depends(get_db)
) -> ApplicationResponse:
    """
    Update application status (employer only, must own the job).
    Triggers email notification, real-time event, and analytics tracking.
    """
    # Query application with eager-loaded relationships
    result = await db.execute(
        select(Application)
        .options(
            selectinload(Application.student),
            selectinload(Application.job).selectinload(Job.employer)
        )
        .where(Application.id == application_id)
    )
    application = result.scalar_one_or_none()
    
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )
    
    # Verify job ownership
    if application.job.employer_id != current_employer.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to update this application"
        )
    
    # Store old status for tracking
    old_status = application.status
    new_status = status_update.status
    
    # Validate status transition (basic validation)
    if old_status == new_status:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New status must be different from current status"
        )
    
    # Define allowed status transitions
    ALLOWED_TRANSITIONS = {
        'applied': ['screening', 'shortlisted', 'rejected', 'withdrawn'],
        'screening': ['shortlisted', 'interviewed', 'rejected', 'withdrawn'],
        'shortlisted': ['interviewed', 'offered', 'rejected', 'withdrawn'],
        'interviewed': ['offered', 'rejected', 'withdrawn'],
        'offered': [],  # Final state - no further transitions
        'rejected': [],  # Final state - no further transitions
        'withdrawn': []  # Final state - no further transitions
    }
    
    # Validate transition is allowed
    allowed_next_states = ALLOWED_TRANSITIONS.get(old_status, [])
    if new_status not in allowed_next_states:
        if old_status in ['offered', 'rejected', 'withdrawn']:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot transition from final state '{old_status}'"
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status transition from '{old_status}' to '{new_status}'. Allowed: {', '.join(allowed_next_states)}"
        )
    
    # Update application status
    application.status = new_status
    application.updated_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(application)
    
    # Update resume version metrics for A/B testing
    if application.resume_version:
        background_tasks.add_task(
            update_resume_version_metrics,
            db=db,
            version_id=application.resume_version,
            status=new_status,
            previous_status=old_status
        )
    
    # Send interview invitation email if transitioning to 'interviewed' status
    if new_status == 'interviewed' and status_update.interview_details:
        try:
            from tasks.notification_tasks import send_interview_invitation_task
            interview_data = status_update.interview_details.model_dump() if status_update.interview_details else {}
            send_interview_invitation_task.delay(
                str(application.id),
                interview_data
            )
        except Exception as e:
            logger.error(f"Failed to enqueue interview invitation: {e}")
            # Don't fail the request if email fails
    
    # Invalidate caches
    background_tasks.add_task(
        invalidate_application_caches,
        student_id=application.student_id,
        job_id=application.job_id
    )
    
    # Send email notification via Celery (async, non-blocking)
    try:
        from tasks.notification_tasks import send_application_notification_task
        send_application_notification_task.delay(str(application.id), 'status_update')
    except Exception as e:
        logger.error(f"Failed to enqueue status update notification: {e}")
        # Don't fail the request if email fails
    
    # Emit real-time Socket.io event (async, non-blocking)
    try:
        socket_service = request.app.state.socket_service
        await socket_service.emit_application_status_update(
            student_id=application.student_id,
            application_data={
                'application_id': application.id,
                'job_id': application.job_id,
                'job_title': application.job.title,
                'company_name': application.job.employer.company_name,
                'old_status': old_status,
                'new_status': new_status,
                'message': f"Your application for {application.job.title} is now {new_status}"
            }
        )
    except Exception as e:
        logger.error(f"Failed to emit Socket.io event: {e}")
        # Don't fail the request if socket fails
    
    # Track analytics event (async, non-blocking)
    try:
        await analytics_service.track_status_change(
            application_id=application.id,
            old_status=old_status,
            new_status=new_status,
            changed_by=current_employer.id,
            job_id=application.job_id
        )
    except Exception as e:
        logger.error(f"Failed to track analytics event: {e}")
        # Don't fail the request if analytics fails
    
    return ApplicationResponse.model_validate(application)


@router.post("/generate-cover-letter", response_model=GenerateCoverLetterResponse)
async def generate_cover_letter(
    request: GenerateCoverLetterRequest,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
) -> GenerateCoverLetterResponse:
    """
    Generate AI cover letter without submitting application (preview).
    """
    # Query job
    result = await db.execute(select(Job).where(Job.id == request.job_id))
    job = result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    try:
        # Generate cover letter
        cover_letter = await cover_letter_generator.generate_cover_letter(
            student=current_student,
            job=job,
            custom_notes=request.custom_notes
        )
        
        # Track analytics event (async, non-blocking)
        try:
            await analytics_service.track_cover_letter_generated(
                student_id=current_student.id,
                job_id=job.id,
                used_ai=True
            )
        except Exception as e:
            logger.error(f"Failed to track analytics event: {e}")
        
        company_name = job.employer.company_name if job.employer else "the company"
        
        return GenerateCoverLetterResponse(
            cover_letter=cover_letter,
            job_title=job.title,
            company_name=company_name
        )
        
    except Exception as e:
        logger.error(f"Cover letter generation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate cover letter. Please try again or write one manually."
        )


@router.get("/jobs/{job_id}/applications", response_model=List[ApplicationWithStudentResponse], deprecated=True)
async def get_job_applications(
    job_id: str,
    current_employer: Employer = Depends(get_current_employer),
    db: AsyncSession = Depends(get_db)
) -> List[ApplicationWithStudentResponse]:
    """
    Get all applications for a job (employer only, must own job).
    
    **DEPRECATED**: Use `/api/jobs/{job_id}/applications` instead.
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
            detail="You don't have permission to view these applications"
        )
    
    # Try cache
    cache_key = f"applications:job:{job_id}"
    try:
        cached = await redis_client.get(cache_key)
        if cached:
            return cached
    except Exception as e:
        logger.error(f"Cache retrieval failed: {e}")
    
    # Query applications with student data
    result = await db.execute(
        select(Application)
        .where(Application.job_id == job_id)
        .order_by(desc(Application.match_score), desc(Application.applied_at))
    )
    applications = result.scalars().all()
    
    # Build response with student details
    response_list = []
    for app in applications:
        student = app.student
        
        # Get top 5 skills
        top_skills = []
        if student and student.skills:
            top_skills = [
                {"skill_name": s.skill_name, "proficiency": s.proficiency_level}
                for s in sorted(student.skills, key=lambda x: x.proficiency_level or 0, reverse=True)[:5]
            ]
        
        app_data = {
            "id": app.id,
            "student_id": app.student_id,
            "job_id": app.job_id,
            "status": app.status,
            "match_score": app.match_score,
            "cover_letter": app.cover_letter,
            "applied_at": app.applied_at,
            "updated_at": app.updated_at,
            "viewed_by_employer": app.viewed_by_employer,
            "student_first_name": student.first_name if student else None,
            "student_last_name": student.last_name if student else None,
            "student_branch": student.branch if student else None,
            "student_year": student.year if student else None,
            "student_cgpa": student.cgpa if student else None,
            "student_career_readiness_score": student.career_readiness_score if student else None,
            "student_resume_url": student.resume_url if student else None,
            "student_skills": top_skills,
        }
        
        response_list.append(ApplicationWithStudentResponse.model_validate(app_data))
        
        # Mark as viewed
        if not app.viewed_by_employer:
            app.viewed_by_employer = True
            app.viewed_at = datetime.utcnow()
    
    # Commit view updates
    await db.commit()
    
    # Cache result (5 minutes TTL)
    try:
        await redis_client.set(cache_key, [app.model_dump() for app in response_list], ttl=300)
    except Exception as e:
        logger.error(f"Cache storage failed: {e}")
    
    return response_list

