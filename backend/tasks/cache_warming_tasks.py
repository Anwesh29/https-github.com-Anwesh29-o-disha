"""Cache warming tasks for pre-populating frequently accessed data during off-peak hours"""
from celery_app import celery_app
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
import asyncio
import logging
from typing import List

from database import AsyncSessionLocal
from models.student import Student
from models.college import College
from models.job import Job
from services.crs_calculator import CRSCalculator
from services.recommendation_service import RecommendationService
from services.matching_service import MatchingService
from services.redis_client import RedisClient

logger = logging.getLogger(__name__)


@celery_app.task(name='tasks.warm_student_caches', bind=True)
def warm_student_caches_task(self):
    """
    Pre-compute CRS, recommendations, and matches for active students
    
    Runs daily at 2 AM during off-peak hours to ensure first request of the day is fast.
    Processes students in batches to avoid overwhelming the system.
    """
    logger.info("Starting student cache warming task")
    
    async def _warm_caches():
        async with AsyncSessionLocal() as session:
            try:
                # Query active students in final years (3rd and 4th year)
                stmt = select(Student).where(
                    Student.is_active == True,
                    Student.year.in_([3, 4])
                )
                result = await session.execute(stmt)
                students = result.scalars().all()
                
                logger.info(f"Found {len(students)} active students to warm caches for")
                
                # Initialize services
                crs_service = CRSCalculator()
                recommendation_service = RecommendationService()
                matching_service = MatchingService()
                redis_client = RedisClient()
                
                # Process in batches of 50
                batch_size = 50
                total_warmed = 0
                
                for i in range(0, len(students), batch_size):
                    batch = students[i:i + batch_size]
                    
                    for student in batch:
                        try:
                            # Warm CRS cache if not cached
                            crs_key = f"crs:{student.id}"
                            if not await redis_client.exists(crs_key):
                                await crs_service.calculate_crs(student.id, session)
                                logger.debug(f"Warmed CRS cache for student {student.id}")
                            
                            # Warm career recommendations cache if not cached
                            rec_key = f"recommendations:{student.id}:3"
                            if not await redis_client.exists(rec_key):
                                await recommendation_service.get_recommendations(student.id, top_k=3, db=session)
                                logger.debug(f"Warmed recommendations cache for student {student.id}")
                            
                            # Warm job matches cache if not cached
                            matches_key = f"matches:student:{student.id}:jobs:10"
                            if not await redis_client.exists(matches_key):
                                await matching_service.find_matching_jobs(student.id, top_k=10, db=session)
                                logger.debug(f"Warmed matches cache for student {student.id}")
                            
                            total_warmed += 1
                            
                        except Exception as e:
                            logger.error(f"Error warming cache for student {student.id}: {e}")
                            continue
                    
                    # Sleep between batches to avoid overwhelming system
                    if i + batch_size < len(students):
                        await asyncio.sleep(2)
                
                logger.info(f"Cache warming completed. Warmed caches for {total_warmed}/{len(students)} students")
                return total_warmed
                
            except Exception as e:
                logger.error(f"Error in cache warming task: {e}")
                raise
    
    # Run async function in sync context
    loop = asyncio.get_event_loop()
    return loop.run_until_complete(_warm_caches())


@celery_app.task(name='tasks.warm_university_analytics_cache', bind=True)
def warm_university_analytics_cache_task(self):
    """
    Pre-compute analytics for all colleges
    
    Runs daily at 3 AM to ensure placement officers see instant analytics on first access.
    """
    logger.info("Starting university analytics cache warming task")
    
    async def _warm_analytics():
        async with AsyncSessionLocal() as session:
            try:
                # Query all colleges
                stmt = select(College)
                result = await session.execute(stmt)
                colleges = result.scalars().all()
                
                logger.info(f"Found {len(colleges)} colleges to warm analytics for")
                
                # Import analytics service (avoid circular imports)
                from services.university_analytics_service import UniversityAnalyticsService
                analytics_service = UniversityAnalyticsService()
                
                total_warmed = 0
                
                for college in colleges:
                    try:
                        # Warm overview analytics cache
                        await analytics_service.get_overview_analytics(college.id, session)
                        logger.debug(f"Warmed analytics cache for college {college.id}")
                        total_warmed += 1
                        
                        # Sleep between colleges to distribute load
                        await asyncio.sleep(1)
                        
                    except Exception as e:
                        logger.error(f"Error warming analytics for college {college.id}: {e}")
                        continue
                
                logger.info(f"Analytics cache warming completed. Warmed {total_warmed}/{len(colleges)} colleges")
                return total_warmed
                
            except Exception as e:
                logger.error(f"Error in analytics cache warming task: {e}")
                raise
    
    # Run async function in sync context
    loop = asyncio.get_event_loop()
    return loop.run_until_complete(_warm_analytics())


@celery_app.task(name='tasks.warm_job_matches_cache', bind=True)
def warm_job_matches_cache_task(self):
    """
    Pre-compute matches for all active jobs
    
    Runs daily at 4 AM to ensure employers see instant candidate rankings.
    """
    logger.info("Starting job matches cache warming task")
    
    async def _warm_job_matches():
        async with AsyncSessionLocal() as session:
            try:
                # Query all active jobs
                stmt = select(Job).where(Job.status == 'active')
                result = await session.execute(stmt)
                jobs = result.scalars().all()
                
                logger.info(f"Found {len(jobs)} active jobs to warm matches for")
                
                matching_service = MatchingService()
                redis_client = RedisClient()
                
                total_warmed = 0
                
                for job in jobs:
                    try:
                        # Warm job candidate matches cache if not cached
                        matches_key = f"matches:job:{job.id}:candidates:10"
                        if not await redis_client.exists(matches_key):
                            await matching_service.find_matching_candidates(job.id, top_k=10, db=session)
                            logger.debug(f"Warmed matches cache for job {job.id}")
                            total_warmed += 1
                        
                        # Sleep between jobs to distribute load
                        await asyncio.sleep(0.5)
                        
                    except Exception as e:
                        logger.error(f"Error warming matches for job {job.id}: {e}")
                        continue
                
                logger.info(f"Job matches cache warming completed. Warmed {total_warmed}/{len(jobs)} jobs")
                return total_warmed
                
            except Exception as e:
                logger.error(f"Error in job matches cache warming task: {e}")
                raise
    
    # Run async function in sync context
    loop = asyncio.get_event_loop()
    return loop.run_until_complete(_warm_job_matches())

