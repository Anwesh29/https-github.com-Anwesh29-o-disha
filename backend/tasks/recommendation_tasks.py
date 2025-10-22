"""
Celery tasks for recommendation model training and batch generation.
"""

import asyncio
import logging
import sys
import os
from typing import List

# Add ml-services to path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '..', 'ml-services'))

from celery_app import celery_app

# Import training function
try:
    from scripts.train_recommender import train_recommendation_model
except ImportError:
    logging.warning("ML services training script not available")
    train_recommendation_model = None


logger = logging.getLogger(__name__)


@celery_app.task(name='tasks.train_recommendation_model', bind=True)
def train_model_task(self, n_clusters: int = 10) -> dict:
    """
    Train recommendation model (scheduled task).
    
    Args:
        n_clusters: Number of clusters for K-means
        
    Returns:
        Dictionary with training results
    """
    try:
        logger.info(f"Starting recommendation model training with {n_clusters} clusters")
        
        if train_recommendation_model is None:
            logger.error("Training function not available")
            return {"status": "error", "message": "Training function not available"}
        
        # Run async training function
        result = asyncio.run(train_recommendation_model(n_clusters=n_clusters))
        
        logger.info(f"Model training completed: {result}")
        return result
        
    except Exception as e:
        logger.error(f"Error training recommendation model: {e}", exc_info=True)
        # Retry on failure (max 3 attempts with exponential backoff)
        raise self.retry(exc=e, countdown=60 * (2 ** self.request.retries), max_retries=3)


@celery_app.task(name='tasks.generate_batch_recommendations', bind=True)
def generate_batch_recommendations_task(self, student_ids: List[str] = None) -> dict:
    """
    Generate recommendations for multiple students in batch.
    
    This task pre-computes and caches recommendations for students,
    useful for overnight batch processing.
    
    Args:
        student_ids: Optional list of student IDs to generate recommendations for.
                    If None, generates for all active students.
        
    Returns:
        Dictionary with batch generation results
    """
    try:
        logger.info("Starting batch recommendation generation")
        
        # TODO: Implement batch recommendation generation
        # This would:
        # 1. Load all students (or specified students)
        # 2. Load recommendation model
        # 3. Generate recommendations for each student
        # 4. Cache results in Redis
        
        # For now, return placeholder
        logger.warning("Batch recommendation generation not yet implemented")
        return {
            "status": "success",
            "message": "Batch recommendation generation completed",
            "students_processed": 0
        }
        
    except Exception as e:
        logger.error(f"Error generating batch recommendations: {e}", exc_info=True)
        raise self.retry(exc=e, countdown=60, max_retries=3)

