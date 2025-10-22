"""Celery tasks for Career Readiness Score calculation"""
import asyncio
import logging
from celery_app import celery_app
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import select
from models import Student, CRSHistory
from services import CRSCalculator, RedisClient
from config import settings
from datetime import datetime


logger = logging.getLogger(__name__)


# Create async engine for tasks
task_engine = create_async_engine(settings.get_async_database_url())
TaskSessionLocal = async_sessionmaker(task_engine, expire_on_commit=False)


@celery_app.task(name='tasks.calculate_crs', bind=True, max_retries=3)
def calculate_crs_task(self, student_id: str) -> dict:
    """
    Calculate Career Readiness Score for a student (Celery task)
    
    Args:
        student_id: Student UUID
        
    Returns:
        Dictionary with CRS data
    """
    try:
        # Run async function in event loop
        result = asyncio.run(_calculate_crs_async(student_id))
        return result
    except Exception as e:
        logger.error(f"Error calculating CRS for student {student_id}: {e}")
        # Retry with exponential backoff
        raise self.retry(exc=e, countdown=2 ** self.request.retries)


async def _calculate_crs_async(student_id: str) -> dict:
    """
    Async implementation of CRS calculation
    
    Args:
        student_id: Student UUID
        
    Returns:
        Dictionary with CRS data
    """
    async with TaskSessionLocal() as session:
        try:
            # Load student with relationships
            stmt = select(Student).where(Student.id == student_id)
            result = await session.execute(stmt)
            student = result.scalar_one_or_none()
            
            if not student:
                raise ValueError(f"Student {student_id} not found")
            
            # Initialize calculator
            calculator = CRSCalculator()
            
            # Calculate CRS
            crs_data = calculator.calculate_crs(student)
            
            # Update student's career_readiness_score
            student.career_readiness_score = crs_data["overall_score"]
            
            # Create CRSHistory record
            history = CRSHistory(
                student_id=student_id,
                overall_score=crs_data["overall_score"],
                technical_skills_score=crs_data["technical_skills_score"],
                academic_score=crs_data["academic_score"],
                soft_skills_score=crs_data["soft_skills_score"],
                industry_alignment_score=crs_data["industry_alignment_score"],
                profile_quality_score=crs_data["profile_quality_score"],
                breakdown=crs_data["breakdown"],
                calculated_at=crs_data["calculated_at"]
            )
            
            session.add(history)
            await session.commit()
            
            # Cache result in Redis
            redis_client = RedisClient()
            await redis_client.set(f"crs:{student_id}", crs_data, ttl=3600)
            
            logger.info(f"Successfully calculated CRS for student {student_id}: {crs_data['overall_score']}")
            
            return {
                "status": "success",
                "student_id": student_id,
                "overall_score": crs_data["overall_score"],
            }
            
        except Exception as e:
            logger.error(f"Error in async CRS calculation for student {student_id}: {e}")
            await session.rollback()
            raise

