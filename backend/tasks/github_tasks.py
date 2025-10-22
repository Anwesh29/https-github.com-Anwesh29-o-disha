"""
GitHub Tasks - Celery tasks for periodic GitHub repository syncing and stats updates.
Follows the pattern from vector_tasks.py and matching_tasks.py.
"""

import asyncio
import logging
from typing import Dict
from celery_app import celery_app
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import select
from config import settings
from models.student import Student
from models.project import Project
from services.github_integration_service import GitHubIntegrationService

logger = logging.getLogger(__name__)

# Create async engine for tasks (use async database URL)
TaskEngine = create_async_engine(settings.get_async_database_url(), echo=False)
TaskSessionLocal = async_sessionmaker(
    TaskEngine, class_=AsyncSession, expire_on_commit=False
)


@celery_app.task(name='tasks.sync_student_github', bind=True, max_retries=3)
def sync_student_github_task(self, student_id: str) -> Dict:
    """
    Sync student's GitHub repositories to their profile.
    
    Args:
        student_id: Student UUID
        
    Returns:
        Dict with status and counts
    """
    try:
        result = asyncio.run(_sync_student_github_async(student_id))
        logger.info(f"GitHub sync completed for student {student_id}: {result}")
        return result
    except Exception as e:
        logger.error(f"Error in sync_student_github_task for {student_id}: {str(e)}")
        # Retry with exponential backoff
        raise self.retry(exc=e, countdown=60 * (2 ** self.request.retries))


async def _sync_student_github_async(student_id: str) -> Dict:
    """Async implementation of GitHub sync."""
    async with TaskSessionLocal() as db:
        try:
            # Load student
            query = select(Student).where(Student.id == student_id)
            result = await db.execute(query)
            student = result.scalar_one_or_none()
            
            if not student:
                return {'status': 'error', 'message': 'Student not found'}
            
            if not student.github_url:
                return {'status': 'error', 'message': 'No GitHub URL set'}
            
            # Initialize GitHub service
            github_service = GitHubIntegrationService()
            
            # Sync projects
            sync_results = await github_service.sync_student_github_projects(
                student=student,
                db=db
            )
            
            return {
                'status': 'success',
                'student_id': student_id,
                'projects_synced': sync_results['projects_synced'],
                'projects_created': sync_results['projects_created'],
                'projects_updated': sync_results['projects_updated'],
                'errors': sync_results.get('errors', [])
            }
            
        except Exception as e:
            logger.error(f"Error syncing GitHub for student {student_id}: {str(e)}")
            raise


@celery_app.task(name='tasks.update_all_github_stats', bind=True)
def update_all_github_stats_task(self) -> Dict:
    """
    Update GitHub stats for all projects with github_url.
    Scheduled to run daily.
    
    Returns:
        Dict with update summary
    """
    try:
        result = asyncio.run(_update_all_github_stats_async())
        logger.info(f"GitHub stats update completed: {result}")
        return result
    except Exception as e:
        logger.error(f"Error in update_all_github_stats_task: {str(e)}")
        return {'status': 'error', 'message': str(e)}


async def _update_all_github_stats_async() -> Dict:
    """Async implementation of GitHub stats update."""
    async with TaskSessionLocal() as db:
        try:
            # Query all projects with github_url
            query = select(Project).where(Project.github_url.isnot(None))
            result = await db.execute(query)
            projects = result.scalars().all()
            
            logger.info(f"Updating GitHub stats for {len(projects)} projects")
            
            # Initialize GitHub service
            github_service = GitHubIntegrationService()
            
            # Update each project
            updated_count = 0
            error_count = 0
            
            for project in projects:
                try:
                    success = await github_service.update_project_github_stats(
                        project=project,
                        db=db
                    )
                    
                    if success:
                        updated_count += 1
                    else:
                        error_count += 1
                    
                    # Rate limiting: sleep between requests to avoid GitHub API limits
                    await asyncio.sleep(1)  # 1 second delay between requests
                    
                except Exception as e:
                    logger.error(f"Error updating project {project.id}: {str(e)}")
                    error_count += 1
                    continue
            
            return {
                'status': 'success',
                'total_projects': len(projects),
                'updated': updated_count,
                'errors': error_count
            }
            
        except Exception as e:
            logger.error(f"Error updating all GitHub stats: {str(e)}")
            raise


@celery_app.task(name='tasks.sync_all_students_github', bind=True)
def sync_all_students_github_task(self) -> Dict:
    """
    Batch sync GitHub projects for all students with github_url.
    Scheduled to run weekly.
    
    Returns:
        Dict with sync summary
    """
    try:
        result = asyncio.run(_sync_all_students_github_async())
        logger.info(f"Batch GitHub sync completed: {result}")
        return result
    except Exception as e:
        logger.error(f"Error in sync_all_students_github_task: {str(e)}")
        return {'status': 'error', 'message': str(e)}


async def _sync_all_students_github_async() -> Dict:
    """Async implementation of batch GitHub sync."""
    async with TaskSessionLocal() as db:
        try:
            # Query all students with github_url
            query = select(Student).where(Student.github_url.isnot(None))
            result = await db.execute(query)
            students = result.scalars().all()
            
            logger.info(f"Syncing GitHub for {len(students)} students")
            
            # Initialize GitHub service
            github_service = GitHubIntegrationService()
            
            # Sync each student
            total_projects_synced = 0
            total_projects_created = 0
            total_projects_updated = 0
            students_processed = 0
            
            for student in students:
                try:
                    sync_results = await github_service.sync_student_github_projects(
                        student=student,
                        db=db
                    )
                    
                    total_projects_synced += sync_results['projects_synced']
                    total_projects_created += sync_results['projects_created']
                    total_projects_updated += sync_results['projects_updated']
                    students_processed += 1
                    
                    # Rate limiting: sleep between students to avoid GitHub API limits
                    # With token: 5000 requests/hour = ~1.4 requests/second
                    # Be conservative: 1 request every 2 seconds
                    await asyncio.sleep(2)
                    
                except Exception as e:
                    logger.error(f"Error syncing student {student.id}: {str(e)}")
                    continue
            
            return {
                'status': 'success',
                'students_total': len(students),
                'students_processed': students_processed,
                'projects_synced': total_projects_synced,
                'projects_created': total_projects_created,
                'projects_updated': total_projects_updated
            }
            
        except Exception as e:
            logger.error(f"Error syncing all students: {str(e)}")
            raise

