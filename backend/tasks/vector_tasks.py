"""
Celery tasks for Vector Search and Semantic Embeddings

Background tasks for:
1. Generating and indexing student embeddings when profiles are updated
2. Generating and indexing job embeddings when jobs are posted/updated
3. Batch indexing for initial setup or reindexing
"""

import asyncio
import logging
from typing import Dict, List
from datetime import datetime

from celery_app import celery_app
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload

from models.student import Student
from models.job import Job
from services.vector_search_service import VectorSearchService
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


@celery_app.task(name='tasks.generate_student_embedding', bind=True, max_retries=3)
def generate_student_embedding_task(self, student_id: str) -> Dict:
    """
    Generate and index student embedding in Weaviate when profile is updated
    
    Args:
        student_id: ID of the student to generate embedding for
        
    Returns:
        Dict with status and student_id
    """
    try:
        logger.info(f"Starting embedding generation for student {student_id}")
        result = asyncio.run(_generate_student_embedding_async(student_id))
        logger.info(f"Completed embedding generation for student {student_id}: {result}")
        return result
    except Exception as e:
        logger.error(f"Error in generate_student_embedding_task for student {student_id}: {str(e)}", exc_info=True)
        # Retry with exponential backoff
        raise self.retry(exc=e, countdown=60 * (2 ** self.request.retries))


async def _generate_student_embedding_async(student_id: str) -> Dict:
    """
    Async implementation of student embedding generation
    """
    async with TaskSessionLocal() as session:
        try:
            # Load student with relationships
            student_query = select(Student).where(Student.id == student_id).options(
                selectinload(Student.skills),
                selectinload(Student.projects),
                selectinload(Student.certifications),
                selectinload(Student.college)
            )
            student_result = await session.execute(student_query)
            student = student_result.scalar_one_or_none()
            
            if not student:
                logger.error(f"Student {student_id} not found")
                return {"status": "error", "message": "Student not found"}
            
            # Initialize VectorSearchService
            vector_service = VectorSearchService()
            
            # Generate and index embedding
            object_id = await vector_service.index_student(student)
            
            if object_id:
                logger.info(f"Successfully indexed student {student_id} in Weaviate")
                return {
                    "status": "success",
                    "student_id": student_id,
                    "indexed": True,
                    "object_id": object_id
                }
            else:
                logger.warning(f"Failed to index student {student_id} (service unavailable)")
                return {
                    "status": "warning",
                    "student_id": student_id,
                    "indexed": False,
                    "message": "Vector search service unavailable"
                }
        except Exception as e:
            logger.error(f"Error generating student embedding: {str(e)}", exc_info=True)
            raise


@celery_app.task(name='tasks.generate_job_embedding', bind=True, max_retries=3)
def generate_job_embedding_task(self, job_id: str) -> Dict:
    """
    Generate and index job embedding when job is posted or updated
    
    Args:
        job_id: ID of the job to generate embedding for
        
    Returns:
        Dict with status and job_id
    """
    try:
        logger.info(f"Starting embedding generation for job {job_id}")
        result = asyncio.run(_generate_job_embedding_async(job_id))
        logger.info(f"Completed embedding generation for job {job_id}: {result}")
        return result
    except Exception as e:
        logger.error(f"Error in generate_job_embedding_task for job {job_id}: {str(e)}", exc_info=True)
        # Retry with exponential backoff
        raise self.retry(exc=e, countdown=60 * (2 ** self.request.retries))


async def _generate_job_embedding_async(job_id: str) -> Dict:
    """
    Async implementation of job embedding generation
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
            
            # Initialize VectorSearchService
            vector_service = VectorSearchService()
            
            # Generate and index embedding
            object_id = await vector_service.index_job(job)
            
            if object_id:
                logger.info(f"Successfully indexed job {job_id} in Weaviate")
                return {
                    "status": "success",
                    "job_id": job_id,
                    "indexed": True,
                    "object_id": object_id
                }
            else:
                logger.warning(f"Failed to index job {job_id} (service unavailable)")
                return {
                    "status": "warning",
                    "job_id": job_id,
                    "indexed": False,
                    "message": "Vector search service unavailable"
                }
        except Exception as e:
            logger.error(f"Error generating job embedding: {str(e)}", exc_info=True)
            raise


@celery_app.task(name='tasks.batch_index_all_students', bind=True)
def batch_index_all_students_task(self) -> Dict:
    """
    Initial indexing of all existing students (run once during setup)
    
    Returns:
        Dict with count of indexed students
    """
    try:
        logger.info("Starting batch indexing of all students")
        result = asyncio.run(_batch_index_all_students_async())
        logger.info(f"Completed batch indexing: {result}")
        return result
    except Exception as e:
        logger.error(f"Error in batch_index_all_students_task: {str(e)}", exc_info=True)
        raise


async def _batch_index_all_students_async() -> Dict:
    """
    Async implementation of batch student indexing
    """
    async with TaskSessionLocal() as session:
        try:
            # Query all active students
            student_query = select(Student).where(
                Student.is_active == True
            ).options(
                selectinload(Student.skills),
                selectinload(Student.projects),
                selectinload(Student.certifications),
                selectinload(Student.college)
            )
            
            result = await session.execute(student_query)
            students = result.scalars().all()
            
            logger.info(f"Found {len(students)} active students to index")
            
            # Initialize VectorSearchService
            vector_service = VectorSearchService()
            
            # Batch index students
            count = await vector_service.batch_index_students(students)
            
            return {
                "status": "success",
                "total_students": len(students),
                "indexed_count": count,
                "completed_at": datetime.utcnow().isoformat()
            }
        except Exception as e:
            logger.error(f"Error in batch student indexing: {str(e)}", exc_info=True)
            raise


@celery_app.task(name='tasks.batch_index_all_jobs', bind=True)
def batch_index_all_jobs_task(self) -> Dict:
    """
    Initial indexing of all active jobs (run once during setup)
    
    Returns:
        Dict with count of indexed jobs
    """
    try:
        logger.info("Starting batch indexing of all jobs")
        result = asyncio.run(_batch_index_all_jobs_async())
        logger.info(f"Completed batch indexing: {result}")
        return result
    except Exception as e:
        logger.error(f"Error in batch_index_all_jobs_task: {str(e)}", exc_info=True)
        raise


async def _batch_index_all_jobs_async() -> Dict:
    """
    Async implementation of batch job indexing
    """
    async with TaskSessionLocal() as session:
        try:
            # Query all active jobs
            job_query = select(Job).where(
                Job.status == "active"
            ).options(
                selectinload(Job.skills),
                selectinload(Job.employer)
            )
            
            result = await session.execute(job_query)
            jobs = result.scalars().all()
            
            logger.info(f"Found {len(jobs)} active jobs to index")
            
            # Initialize VectorSearchService
            vector_service = VectorSearchService()
            
            # Batch index jobs
            count = await vector_service.batch_index_jobs(jobs)
            
            return {
                "status": "success",
                "total_jobs": len(jobs),
                "indexed_count": count,
                "completed_at": datetime.utcnow().isoformat()
            }
        except Exception as e:
            logger.error(f"Error in batch job indexing: {str(e)}", exc_info=True)
            raise

