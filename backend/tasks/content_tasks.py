"""
Celery tasks for content scraping and recommendation updates.
"""

import asyncio
import logging
from typing import Dict
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from celery_app import celery_app
from config import settings
from services.content_curation_service import ContentCurationService
from services.content_recommendation_service import ContentRecommendationService

logger = logging.getLogger(__name__)

# Create task-specific database session
task_engine = create_async_engine(settings.get_async_database_url(), echo=False)
TaskSessionLocal = async_sessionmaker(
    task_engine,
    class_=AsyncSession,
    expire_on_commit=False
)


@celery_app.task(name='tasks.scrape_content', bind=True, max_retries=3)
def scrape_content_task(self, source_type: str = 'all') -> Dict:
    """
    Scrape content from RSS feeds and external sources.
    
    Args:
        source_type: Type of content to scrape ('tech_news', 'odisha_ecosystem', 'all')
        
    Returns:
        Dict with status and count of articles scraped
    """
    try:
        logger.info(f"Starting content scraping task: {source_type}")
        
        # Run async scraping function
        result = asyncio.run(_scrape_content_async(source_type))
        
        logger.info(f"Content scraping completed: {result}")
        return result
        
    except Exception as e:
        logger.error(f"Error in content scraping task: {e}")
        # Retry with exponential backoff
        raise self.retry(exc=e, countdown=60 * (2 ** self.request.retries))


async def _scrape_content_async(source_type: str) -> Dict:
    """
    Async implementation of content scraping.
    
    Args:
        source_type: Type of content to scrape
        
    Returns:
        Dict with scraping results
    """
    total_articles = 0
    
    async with TaskSessionLocal() as db:
        try:
            # Initialize curation service
            curation_service = ContentCurationService()
            
            # Scrape based on source type
            if source_type == 'tech_news':
                count = await curation_service.scrape_tech_news(db)
                total_articles += count
                logger.info(f"Scraped {count} tech news articles")
                
            elif source_type == 'odisha_ecosystem':
                count = await curation_service.scrape_odisha_ecosystem(db)
                total_articles += count
                logger.info(f"Scraped {count} Odisha ecosystem articles")
                
            elif source_type == 'all':
                # Scrape all sources
                tech_count = await curation_service.scrape_tech_news(db)
                odisha_count = await curation_service.scrape_odisha_ecosystem(db)
                total_articles = tech_count + odisha_count
                logger.info(f"Scraped {tech_count} tech news + {odisha_count} Odisha articles")
                
            else:
                logger.warning(f"Unknown source type: {source_type}")
                return {
                    'status': 'error',
                    'message': f'Unknown source type: {source_type}',
                    'articles_scraped': 0
                }
            
            return {
                'status': 'success',
                'message': f'Successfully scraped {total_articles} articles',
                'articles_scraped': total_articles,
                'source_type': source_type
            }
            
        except Exception as e:
            logger.error(f"Error in async content scraping: {e}")
            await db.rollback()
            return {
                'status': 'error',
                'message': str(e),
                'articles_scraped': total_articles
            }


@celery_app.task(name='tasks.update_content_recommendations', bind=True)
def update_content_recommendations_task(self) -> Dict:
    """
    Rebuild content recommendation model with latest engagement data.
    
    Returns:
        Dict with status and metrics
    """
    try:
        logger.info("Starting content recommendation update task")
        
        # Run async update function
        result = asyncio.run(_update_content_recommendations_async())
        
        logger.info(f"Content recommendation update completed: {result}")
        return result
        
    except Exception as e:
        logger.error(f"Error in content recommendation update task: {e}")
        return {
            'status': 'error',
            'message': str(e)
        }


async def _update_content_recommendations_async() -> Dict:
    """
    Async implementation of content recommendation update.
    
    This task trains the collaborative filtering model and caches it in process memory
    for reuse across API requests, avoiding the need to retrain on every feed request.
    
    Returns:
        Dict with update results
    """
    async with TaskSessionLocal() as db:
        try:
            # Initialize recommendation service (don't use cache, we're rebuilding)
            rec_service = ContentRecommendationService(use_cache=False)
            
            # Build interaction matrix from engagement data
            interaction_matrix = await rec_service.build_interaction_matrix(db)
            
            if interaction_matrix.empty:
                logger.warning("No engagement data available for recommendation model")
                return {
                    'status': 'warning',
                    'message': 'No engagement data available',
                    'students': 0,
                    'content_items': 0
                }
            
            # Train collaborative filtering model and save to cache
            rec_service.train_collaborative_filtering(interaction_matrix, save_to_cache=True)
            
            students_count = interaction_matrix.shape[0]
            content_count = interaction_matrix.shape[1]
            
            logger.info(f"Trained and cached recommendation model: {students_count} students × {content_count} content items")
            
            return {
                'status': 'success',
                'message': 'Content recommendation model updated and cached successfully',
                'students': students_count,
                'content_items': content_count,
                'cached': True
            }
            
        except Exception as e:
            logger.error(f"Error in async content recommendation update: {e}")
            return {
                'status': 'error',
                'message': str(e),
                'students': 0,
                'content_items': 0
            }

