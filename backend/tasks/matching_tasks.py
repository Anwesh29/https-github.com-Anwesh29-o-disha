"""
Celery tasks for Job-Student Matching

Background tasks for:
1. Pre-computing matches when jobs are posted
2. Recalculating matches when student profiles are updated
3. Updating match scores for existing applications
"""

import asyncio
import logging
from typing import Dict, List, Optional
from datetime import datetime

from celery_app import celery_app
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload

from models.student import Student
from models.job import Job
from models.application import Application
from services.matching_service import MatchingService
from services.redis_client import RedisClient
from config import settings

logger = logging.getLogger(__name__)

# Create dedicated async engine for Celery tasks
task_engine = create_async_engine(
    settings.get_async_database_url(),
    echo=False,
    pool_pre_ping=True
)
TaskSessionLocal = async_sessionmaker(
    task_engine,
    class_=AsyncSession,
    expire_on_commit=False
)


@celery_app.task(name='tasks.calculate_job_matches', bind=True, max_retries=3)
def calculate_job_matches_task(self, job_id: str) -> Dict:
    """
    Pre-compute matches for all eligible students when a new job is posted
    
    Args:
        job_id: ID of the job to calculate matches for
        
    Returns:
        Dict with status and count of matches calculated
    """
    try:
        logger.info(f"Starting match calculation for job {job_id}")
        result = asyncio.run(_calculate_job_matches_async(job_id))
        logger.info(f"Completed match calculation for job {job_id}: {result}")
        return result
    except Exception as e:
        logger.error(f"Error in calculate_job_matches_task for job {job_id}: {str(e)}", exc_info=True)
        # Retry with exponential backoff
        raise self.retry(exc=e, countdown=60 * (2 ** self.request.retries))


async def _calculate_job_matches_async(job_id: str) -> Dict:
    """
    Async implementation of job match calculation
    """
    async with TaskSessionLocal() as session:
        try:
            # Load job with relationships
            job_query = select(Job).where(Job.id == job_id).options(
                selectinload(Job.skills),
                selectinload(Job.employer)
            )
            job_result = await session.execute(job_query)
            job = job_result.scalar_one_or_none()
            
            if not job:
                logger.error(f"Job {job_id} not found")
                return {"status": "error", "message": "Job not found"}
            
            # Query eligible students (active, 3rd/4th year)
            student_query = select(Student).where(
                and_(
                    Student.is_active == True,
                    Student.year.in_([3, 4])
                )
            ).options(
                selectinload(Student.skills),
                selectinload(Student.certifications),
                selectinload(Student.projects),
                selectinload(Student.college),
                selectinload(Student.crs_history)
            )
            
            # Optional: Filter by branch if job has relevant_branches
            # This would require adding a relevant_branches field to Job model
            
            result = await session.execute(student_query)
            students = result.scalars().all()
            
            logger.info(f"Found {len(students)} eligible students for job {job_id}")
            
            if not students:
                return {
                    "status": "success",
                    "job_id": job_id,
                    "matches_calculated": 0,
                    "message": "No eligible students found"
                }
            
            # Initialize matching service
            matching_service = MatchingService()
            
            # Batch calculate matches
            match_results = await matching_service.batch_calculate_matches(job, students)
            
            # Update match scores for existing applications
            application_updates = 0
            for student_id, match_score, explanation in match_results:
                # Check if student has already applied
                app_query = select(Application).where(
                    and_(
                        Application.job_id == job_id,
                        Application.student_id == student_id
                    )
                )
                app_result = await session.execute(app_query)
                application = app_result.scalar_one_or_none()
                
                if application:
                    # Update existing application match score
                    application.match_score = match_score
                    application_updates += 1
            
            # Commit application updates
            await session.commit()
            
            logger.info(f"Updated {application_updates} application match scores for job {job_id}")
            
            # Cache top 100 matches in Redis with proper response format
            redis_client = RedisClient()
            top_matches = match_results[:100]
            
            # Build candidate results in the same format as the API endpoint
            candidate_results = []
            student_map = {student.id: student for student in students}
            
            for rank, (student_id, match_score, explanation_dict) in enumerate(top_matches, start=1):
                student = student_map.get(student_id)
                if not student:
                    continue
                
                # Build components
                components = []
                for comp_key, comp_data in explanation_dict.items():
                    components.append({
                        "component_name": comp_key.replace('_', ' ').title(),
                        "score": comp_data["score"],
                        "max_score": comp_data["max_score"],
                        "percentage": comp_data["percentage"],
                        "details": comp_data["details"]
                    })
                
                # Generate readable explanation (simplified for cache)
                if match_score >= 90:
                    match_level = "Excellent"
                elif match_score >= 80:
                    match_level = "Very Good"
                elif match_score >= 70:
                    match_level = "Good"
                elif match_score >= 60:
                    match_level = "Fair"
                else:
                    match_level = "Low"
                
                explanation = {
                    "overall_match_level": match_level,
                    "match_score": match_score,
                    "components": components,
                    "strengths": [],
                    "areas_for_improvement": [],
                    "recommendation": ""
                }
                
                # Get top skills
                top_skills = []
                if student.skills:
                    sorted_skills = sorted(
                        student.skills,
                        key=lambda s: s.proficiency_level or 0,
                        reverse=True
                    )[:5]
                    top_skills = [
                        {
                            "skill_name": skill.skill_name,
                            "proficiency_level": skill.proficiency_level
                        }
                        for skill in sorted_skills
                    ]
                
                candidate_results.append({
                    "student_id": student.id,
                    "student_name": f"{student.first_name} {student.last_name}",
                    "student_branch": student.branch,
                    "student_year": student.year,
                    "student_cgpa": student.cgpa,
                    "career_readiness_score": student.career_readiness_score,
                    "match_score": match_score,
                    "rank": rank,
                    "explanation": explanation,
                    "top_skills": top_skills,
                    "has_applied": False  # Will be updated by endpoint
                })
            
            cache_data = {
                "candidates": candidate_results,
                "total_candidates_analyzed": len(students),
                "generated_at": datetime.utcnow().isoformat(),
                "cached": False
            }
            
            cache_key = f"matches:job:{job_id}:candidates:100"
            await redis_client.set(cache_key, cache_data, ttl=3600)
            
            logger.info(f"Cached top 100 matches for job {job_id}")
            
            return {
                "status": "success",
                "job_id": job_id,
                "matches_calculated": len(match_results),
                "applications_updated": application_updates,
                "cached": True
            }
            
        except Exception as e:
            logger.error(f"Error in _calculate_job_matches_async: {str(e)}", exc_info=True)
            await session.rollback()
            raise


@celery_app.task(name='tasks.calculate_student_matches', bind=True, max_retries=3)
def calculate_student_matches_task(self, student_id: str) -> Dict:
    """
    Pre-compute job matches when student profile is significantly updated
    
    Args:
        student_id: ID of the student to calculate matches for
        
    Returns:
        Dict with status and count of matches calculated
    """
    try:
        logger.info(f"Starting match calculation for student {student_id}")
        result = asyncio.run(_calculate_student_matches_async(student_id))
        logger.info(f"Completed match calculation for student {student_id}: {result}")
        return result
    except Exception as e:
        logger.error(f"Error in calculate_student_matches_task for student {student_id}: {str(e)}", exc_info=True)
        raise self.retry(exc=e, countdown=60 * (2 ** self.request.retries))


async def _calculate_student_matches_async(student_id: str) -> Dict:
    """
    Async implementation of student match calculation
    """
    async with TaskSessionLocal() as session:
        try:
            # Load student with relationships
            student_query = select(Student).where(Student.id == student_id).options(
                selectinload(Student.skills),
                selectinload(Student.certifications),
                selectinload(Student.projects),
                selectinload(Student.college),
                selectinload(Student.crs_history)
            )
            student_result = await session.execute(student_query)
            student = student_result.scalar_one_or_none()
            
            if not student:
                logger.error(f"Student {student_id} not found")
                return {"status": "error", "message": "Student not found"}
            
            # Query all active jobs
            job_query = select(Job).where(Job.status == 'active').options(
                selectinload(Job.skills),
                selectinload(Job.employer)
            )
            result = await session.execute(job_query)
            jobs = result.scalars().all()
            
            logger.info(f"Found {len(jobs)} active jobs for student {student_id}")
            
            if not jobs:
                return {
                    "status": "success",
                    "student_id": student_id,
                    "matches_calculated": 0,
                    "message": "No active jobs found"
                }
            
            # Initialize matching service
            matching_service = MatchingService()
            
            # Calculate matches for all jobs
            match_results = []
            for job in jobs:
                try:
                    match_score, explanation = matching_service.calculate_match_score(student, job)
                    match_results.append((job.id, match_score, explanation))
                except Exception as e:
                    logger.error(f"Error calculating match for job {job.id}: {str(e)}")
                    continue
            
            # Sort by match score descending
            match_results.sort(key=lambda x: x[1], reverse=True)
            
            # Update match scores for existing applications
            application_updates = 0
            for job_id, match_score, explanation in match_results:
                # Check if student has applied to this job
                app_query = select(Application).where(
                    and_(
                        Application.job_id == job_id,
                        Application.student_id == student_id
                    )
                )
                app_result = await session.execute(app_query)
                application = app_result.scalar_one_or_none()
                
                if application:
                    # Update application match score
                    application.match_score = match_score
                    application_updates += 1
            
            # Commit application updates
            await session.commit()
            
            logger.info(f"Updated {application_updates} application match scores for student {student_id}")
            
            # Cache top 20 matches in Redis with proper response format
            redis_client = RedisClient()
            top_matches = match_results[:20]
            
            # Build job match results in the same format as the API endpoint
            job_map = {job.id: job for job in jobs}
            job_match_results = []
            
            for rank, (job_id, match_score, explanation_dict) in enumerate(top_matches, start=1):
                job = job_map.get(job_id)
                if not job:
                    continue
                
                # Build components
                components = []
                for comp_key, comp_data in explanation_dict.items():
                    components.append({
                        "component_name": comp_key.replace('_', ' ').title(),
                        "score": comp_data["score"],
                        "max_score": comp_data["max_score"],
                        "percentage": comp_data["percentage"],
                        "details": comp_data["details"]
                    })
                
                # Generate readable explanation (simplified for cache)
                if match_score >= 90:
                    match_level = "Excellent"
                elif match_score >= 80:
                    match_level = "Very Good"
                elif match_score >= 70:
                    match_level = "Good"
                elif match_score >= 60:
                    match_level = "Fair"
                else:
                    match_level = "Low"
                
                explanation = {
                    "overall_match_level": match_level,
                    "match_score": match_score,
                    "components": components,
                    "strengths": [],
                    "areas_for_improvement": [],
                    "recommendation": ""
                }
                
                job_match_results.append({
                    "job_id": job.id,
                    "job_title": job.title,
                    "company_name": job.employer.company_name if job.employer else "Unknown",
                    "match_score": match_score,
                    "rank": rank,
                    "explanation": explanation,
                    "job_details": {
                        "location": job.location,
                        "job_type": job.job_type,
                        "salary_min": job.salary_min,
                        "salary_max": job.salary_max,
                        "posted_at": job.created_at.isoformat() if job.created_at else None
                    }
                })
            
            cache_data = {
                "matches": job_match_results,
                "total_jobs_analyzed": len(jobs),
                "generated_at": datetime.utcnow().isoformat(),
                "cached": False
            }
            
            cache_key = f"matches:student:{student_id}:jobs:20"
            await redis_client.set(cache_key, cache_data, ttl=3600)
            
            logger.info(f"Cached top 20 matches for student {student_id}")
            
            return {
                "status": "success",
                "student_id": student_id,
                "matches_calculated": len(match_results),
                "applications_updated": application_updates,
                "cached": True
            }
            
        except Exception as e:
            logger.error(f"Error in _calculate_student_matches_async: {str(e)}", exc_info=True)
            await session.rollback()
            raise


@celery_app.task(name='tasks.update_application_match_scores', bind=True)
def update_application_match_scores_task(
    self,
    job_id: Optional[str] = None,
    student_id: Optional[str] = None
) -> Dict:
    """
    Recalculate match scores for existing applications
    
    Args:
        job_id: Update all applications for this job (optional)
        student_id: Update all applications by this student (optional)
        
    Returns:
        Dict with status and count of applications updated
    """
    try:
        logger.info(f"Starting application match score update (job_id={job_id}, student_id={student_id})")
        result = asyncio.run(_update_application_match_scores_async(job_id, student_id))
        logger.info(f"Completed application match score update: {result}")
        return result
    except Exception as e:
        logger.error(f"Error in update_application_match_scores_task: {str(e)}", exc_info=True)
        raise


async def _update_application_match_scores_async(
    job_id: Optional[str] = None,
    student_id: Optional[str] = None
) -> Dict:
    """
    Async implementation of application match score update
    """
    async with TaskSessionLocal() as session:
        try:
            # Build query for applications
            app_query = select(Application).options(
                selectinload(Application.student).selectinload(Student.skills),
                selectinload(Application.student).selectinload(Student.certifications),
                selectinload(Application.student).selectinload(Student.projects),
                selectinload(Application.student).selectinload(Student.college),
                selectinload(Application.job).selectinload(Job.skills)
            )
            
            # Apply filters
            if job_id:
                app_query = app_query.where(Application.job_id == job_id)
            if student_id:
                app_query = app_query.where(Application.student_id == student_id)
            
            result = await session.execute(app_query)
            applications = result.scalars().all()
            
            logger.info(f"Found {len(applications)} applications to update")
            
            if not applications:
                return {
                    "status": "success",
                    "applications_updated": 0,
                    "message": "No applications found"
                }
            
            # Initialize matching service
            matching_service = MatchingService()
            
            # Recalculate match scores
            updates = 0
            for application in applications:
                try:
                    match_score, _ = matching_service.calculate_match_score(
                        application.student,
                        application.job
                    )
                    application.match_score = match_score
                    updates += 1
                except Exception as e:
                    logger.error(f"Error updating application {application.id}: {str(e)}")
                    continue
            
            # Commit updates
            await session.commit()
            
            # Invalidate relevant caches
            redis_client = RedisClient()
            if job_id:
                await redis_client.delete_pattern(f"matches:job:{job_id}:*")
            if student_id:
                await redis_client.delete_pattern(f"matches:student:{student_id}:*")
            
            logger.info(f"Updated {updates} application match scores")
            
            return {
                "status": "success",
                "applications_updated": updates,
                "job_id": job_id,
                "student_id": student_id
            }
            
        except Exception as e:
            logger.error(f"Error in _update_application_match_scores_async: {str(e)}", exc_info=True)
            await session.rollback()
            raise

