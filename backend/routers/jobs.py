"""
Jobs router with CRUD endpoints for job posting management.
"""

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, and_, desc, delete, distinct
from sqlalchemy.orm import selectinload
from datetime import datetime
import logging
from typing import List, Optional
import math

from database import get_db
from models import Job, JobSkill, Employer, Application
from schemas.job import (
    JobCreate,
    JobUpdate,
    JobResponse,
    JobListResponse,
    JobSearchFilters,
    PaginatedJobsResponse,
)
from schemas.application import ApplicationWithStudentResponse
from core.deps import get_current_employer, get_current_student
from services import JobDescriptionAnalyzer, RedisClient
from tasks import calculate_job_matches_task, update_application_match_scores_task


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/jobs", tags=["Jobs"])

# Initialize services
job_analyzer = JobDescriptionAnalyzer()
redis_client = RedisClient()


async def invalidate_job_caches(job_id: str = None):
    """Invalidate job-related caches."""
    try:
        # Invalidate job listings cache
        await redis_client.delete_pattern("jobs:list:*")
        
        # Invalidate specific job cache
        if job_id:
            await redis_client.delete(f"job:{job_id}")
    except Exception as e:
        logger.error(f"Failed to invalidate job caches: {e}")


@router.post("", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
async def create_job(
    job_data: JobCreate,
    background_tasks: BackgroundTasks,
    current_employer: Employer = Depends(get_current_employer),
    db: AsyncSession = Depends(get_db)
) -> JobResponse:
    """
    Create a new job posting (employer only).
    Skills can be provided manually or will be auto-extracted from description.
    """
    # Create job record
    job = Job(
        employer_id=current_employer.id,
        title=job_data.title,
        description=job_data.description,
        job_type=job_data.job_type,
        location=job_data.location,
        remote_allowed=job_data.remote_allowed,
        salary_min=job_data.salary_min,
        salary_max=job_data.salary_max,
        experience_required=job_data.experience_required,
        openings=job_data.openings,
        application_deadline=job_data.application_deadline,
        status='draft'  # Start as draft
    )
    
    db.add(job)
    await db.flush()  # Get job.id
    
    # Handle skills
    skills_to_create = job_data.skills if job_data.skills else []
    
    # If no skills provided, analyze job description
    if not skills_to_create:
        try:
            analysis = job_analyzer.analyze_job_description(job_data.description)
            
            # Add required skills
            for skill in analysis.get("required_skills", []):
                skills_to_create.append({
                    "skill_name": skill["skill_name"],
                    "importance": "required",
                    "min_proficiency": skill.get("min_proficiency")
                })
            
            # Add preferred skills (limited to top 5)
            for skill in analysis.get("preferred_skills", [])[:5]:
                skills_to_create.append({
                    "skill_name": skill["skill_name"],
                    "importance": "preferred",
                    "min_proficiency": None
                })
        except Exception as e:
            logger.error(f"Job description analysis failed: {e}")
    
    # Create JobSkill records
    for skill_data in skills_to_create:
        job_skill = JobSkill(
            job_id=job.id,
            skill_name=skill_data.get("skill_name") if isinstance(skill_data, dict) else skill_data.skill_name,
            importance=skill_data.get("importance", "required") if isinstance(skill_data, dict) else skill_data.importance,
            min_proficiency=skill_data.get("min_proficiency") if isinstance(skill_data, dict) else skill_data.min_proficiency,
        )
        db.add(job_skill)
    
    await db.commit()
    
    # Re-query with eager loading to avoid MissingGreenlet errors
    result = await db.execute(
        select(Job)
        .options(selectinload(Job.skills), selectinload(Job.employer))
        .where(Job.id == job.id)
    )
    job = result.scalar_one()
    
    # Invalidate caches in background
    background_tasks.add_task(invalidate_job_caches)
    
    # If job is active, trigger match calculation in background
    if job.status == 'active':
        try:
            calculate_job_matches_task.delay(job.id)
            logger.info(f"Enqueued match calculation for job {job.id}")
        except Exception as e:
            logger.error(f"Failed to enqueue match calculation: {e}")
    
    # Enqueue Celery task for job embedding generation in Weaviate
    try:
        from tasks import generate_job_embedding_task
        generate_job_embedding_task.delay(job.id)
        logger.info(f"Enqueued embedding generation for job {job.id}")
    except Exception as e:
        logger.error(f"Failed to enqueue embedding generation: {e}")
    
    return JobResponse.model_validate(job)


@router.get("/{job_id}", response_model=JobResponse)
async def get_job(
    job_id: str,
    db: AsyncSession = Depends(get_db)
) -> JobResponse:
    """
    Get job details by ID (public endpoint).
    Increments view count.
    """
    # Try cache first
    cache_key = f"job:{job_id}"
    try:
        cached = await redis_client.get(cache_key)
        if cached:
            # Still increment views in database
            result = await db.execute(select(Job).where(Job.id == job_id))
            job = result.scalar_one_or_none()
            if job:
                job.views_count += 1
                await db.commit()
            return cached
    except Exception as e:
        logger.error(f"Cache retrieval failed: {e}")
    
    # Query database with eager loading
    result = await db.execute(
        select(Job)
        .options(selectinload(Job.skills), selectinload(Job.employer))
        .where(Job.id == job_id)
    )
    job = result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # Increment view count
    job.views_count += 1
    await db.commit()
    await db.refresh(job)
    
    # Track analytics event (non-blocking)
    try:
        from services.analytics_service import AnalyticsService
        analytics_service = AnalyticsService()
        # student_id can be extracted from optional auth if needed
        # For now, use None as job views are public
        await analytics_service.track_job_view(
            student_id=None,
            job_id=job_id,
            session_id=None
        )
    except Exception as e:
        logger.error(f"Failed to track job view analytics: {e}")
        # Don't fail the request if analytics fails
    
    # Cache the result (1 hour TTL)
    try:
        response_data = JobResponse.model_validate(job)
        await redis_client.set(cache_key, response_data.model_dump(), ttl=3600)
    except Exception as e:
        logger.error(f"Cache storage failed: {e}")
    
    return JobResponse.model_validate(job)


@router.put("/{job_id}", response_model=JobResponse)
async def update_job(
    job_id: str,
    job_data: JobUpdate,
    background_tasks: BackgroundTasks,
    current_employer: Employer = Depends(get_current_employer),
    db: AsyncSession = Depends(get_db)
) -> JobResponse:
    """
    Update job posting (employer only, must own job).
    """
    # Query job
    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # Verify ownership
    if job.employer_id != current_employer.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to update this job"
        )
    
    # Track if we need to recalculate matches
    old_status = job.status
    skills_updated = job_data.skills is not None
    
    # Update fields
    update_dict = job_data.model_dump(exclude_unset=True, exclude={'skills'})
    
    for field, value in update_dict.items():
        setattr(job, field, value)
    
    # Update skills if provided
    if job_data.skills is not None:
        # Delete existing skills using bulk delete
        await db.execute(
            delete(JobSkill).where(JobSkill.job_id == job_id)
        )
        
        # Create new skills
        for skill_data in job_data.skills:
            job_skill = JobSkill(
                job_id=job.id,
                skill_name=skill_data.skill_name,
                importance=skill_data.importance,
                min_proficiency=skill_data.min_proficiency,
            )
            db.add(job_skill)
    
    job.updated_at = datetime.utcnow()
    
    await db.commit()
    
    # Re-query with eager loading to avoid MissingGreenlet errors
    result = await db.execute(
        select(Job)
        .options(selectinload(Job.skills), selectinload(Job.employer))
        .where(Job.id == job_id)
    )
    job = result.scalar_one()
    
    # Invalidate caches
    background_tasks.add_task(invalidate_job_caches, job_id)
    
    # Trigger match recalculation if needed
    if job.status == 'active' and (old_status != 'active' or skills_updated):
        try:
            if old_status != 'active':
                # Job just became active, calculate all matches
                calculate_job_matches_task.delay(job_id)
                logger.info(f"Enqueued match calculation for newly active job {job_id}")
            elif skills_updated:
                # Skills updated, recalculate existing application match scores
                update_application_match_scores_task.delay(job_id=job_id)
                logger.info(f"Enqueued match score update for job {job_id}")
        except Exception as e:
            logger.error(f"Failed to enqueue match tasks: {e}")
    
    # Enqueue embedding regeneration if description or skills were updated
    description_updated = job_data.description is not None
    if description_updated or skills_updated:
        try:
            from tasks import generate_job_embedding_task
            generate_job_embedding_task.delay(job_id)
            logger.info(f"Enqueued embedding regeneration for job {job_id}")
            # Invalidate semantic search cache
            await redis_client.delete_pattern("search:semantic:*:*:jobs:*")
        except Exception as e:
            logger.error(f"Failed to enqueue embedding regeneration: {e}")
    
    return JobResponse.model_validate(job)


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_job(
    job_id: str,
    background_tasks: BackgroundTasks,
    current_employer: Employer = Depends(get_current_employer),
    db: AsyncSession = Depends(get_db)
) -> None:
    """
    Close/delete job posting (employer only).
    Soft delete by setting status to 'closed' to preserve application history.
    """
    # Query job
    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # Verify ownership
    if job.employer_id != current_employer.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to delete this job"
        )
    
    # Soft delete
    job.status = 'closed'
    job.updated_at = datetime.utcnow()
    
    await db.commit()
    
    # Invalidate caches
    background_tasks.add_task(invalidate_job_caches, job_id)


@router.get("", response_model=PaginatedJobsResponse)
async def list_jobs(
    page: int = 1,
    page_size: int = 20,
    job_type: Optional[str] = None,
    location: Optional[str] = None,
    remote_only: bool = False,
    min_salary: Optional[int] = None,
    max_salary: Optional[int] = None,
    skills: Optional[str] = None,  # Comma-separated skill names
    search_query: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
) -> PaginatedJobsResponse:
    """
    List jobs with search and filters (public endpoint).
    Returns only active jobs.
    """
    # Build cache key
    cache_key = f"jobs:list:{page}:{page_size}:{job_type}:{location}:{remote_only}:{min_salary}:{max_salary}:{skills}:{search_query}"
    
    # Try cache
    try:
        cached = await redis_client.get(cache_key)
        if cached:
            return cached
    except Exception as e:
        logger.error(f"Cache retrieval failed: {e}")
    
    # Build query with eager loading
    query = select(Job).options(selectinload(Job.employer)).where(Job.status == 'active')
    
    # Apply filters
    if job_type:
        query = query.where(Job.job_type == job_type)
    
    if location:
        query = query.where(Job.location.ilike(f"%{location}%"))
    
    if remote_only:
        query = query.where(Job.remote_allowed == True)
    
    if min_salary:
        query = query.where(Job.salary_min >= min_salary)
    
    if max_salary:
        query = query.where(Job.salary_max <= max_salary)
    
    if search_query:
        search_pattern = f"%{search_query}%"
        query = query.where(
            or_(
                Job.title.ilike(search_pattern),
                Job.description.ilike(search_pattern)
            )
        )
    
    if skills:
        # Filter by skills (jobs that have ALL specified skills)
        skill_list = [s.strip() for s in skills.split(',')]
        query = (
            query.join(JobSkill)
            .where(JobSkill.skill_name.in_(skill_list))
            .group_by(Job.id)
            .having(func.count(distinct(JobSkill.skill_name)) == len(skill_list))
        )
    
    # Order by most recent
    query = query.order_by(desc(Job.created_at))
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # Apply pagination
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    
    # Execute query
    result = await db.execute(query)
    jobs = result.scalars().all()
    
    # Build response
    job_list = []
    for job in jobs:
        employer_company_name = job.employer.company_name if job.employer else None
        job_data = {
            "id": job.id,
            "title": job.title,
            "job_type": job.job_type,
            "location": job.location,
            "remote_allowed": job.remote_allowed,
            "salary_min": job.salary_min,
            "salary_max": job.salary_max,
            "applications_count": job.applications_count,
            "created_at": job.created_at,
            "employer_company_name": employer_company_name,
        }
        job_list.append(JobListResponse.model_validate(job_data))
    
    total_pages = math.ceil(total / page_size) if total > 0 else 0
    
    response = PaginatedJobsResponse(
        jobs=job_list,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )
    
    # Cache response (5 minutes TTL)
    try:
        await redis_client.set(cache_key, response.model_dump(), ttl=300)
    except Exception as e:
        logger.error(f"Cache storage failed: {e}")
    
    return response


@router.get("/employer/me/jobs", response_model=List[JobResponse], deprecated=True)
async def get_employer_jobs(
    current_employer: Employer = Depends(get_current_employer),
    db: AsyncSession = Depends(get_db)
) -> List[JobResponse]:
    """
    Get employer's own job postings (all statuses).
    
    **DEPRECATED**: Use `/api/employers/me/jobs` instead.
    """
    # Query employer with eager loaded jobs
    result = await db.execute(
        select(Employer)
        .options(
            selectinload(Employer.jobs)
            .selectinload(Job.skills),
            selectinload(Employer.jobs)
            .selectinload(Job.employer)
        )
        .where(Employer.id == current_employer.id)
    )
    employer = result.scalar_one_or_none()
    
    if not employer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employer not found"
        )
    
    jobs = employer.jobs if employer.jobs else []
    
    return [JobResponse.model_validate(job) for job in jobs]


@router.get("/{job_id}/applications", response_model=List[ApplicationWithStudentResponse])
async def get_job_applications(
    job_id: str,
    current_employer: Employer = Depends(get_current_employer),
    db: AsyncSession = Depends(get_db)
) -> List[ApplicationWithStudentResponse]:
    """
    Get all applications for a job (employer only, must own job).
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

