"""
Utility functions for model loading and saving to S3.
"""

import boto3
import joblib
import os
import tempfile
import logging
import sys

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'backend'))

from config import settings


logger = logging.getLogger(__name__)


def load_model_from_s3(s3_key: str, bucket: str = None):
    """
    Load model from S3.
    
    Args:
        s3_key: S3 key for the model file
        bucket: S3 bucket name (optional, uses settings default)
        
    Returns:
        Loaded model object
    """
    if bucket is None:
        bucket = settings.AWS_S3_BUCKET
    
    try:
        logger.info(f"Loading model from s3://{bucket}/{s3_key}")
        
        # Initialize S3 client
        s3_client = boto3.client(
            's3',
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION
        )
        
        # Download to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pkl') as tmp_file:
            s3_client.download_file(bucket, s3_key, tmp_file.name)
            
            # Load model
            model = joblib.load(tmp_file.name)
            
            # Clean up
            os.unlink(tmp_file.name)
        
        logger.info("Model loaded successfully from S3")
        return model
        
    except Exception as e:
        logger.error(f"Error loading model from S3: {e}")
        raise


def save_model_to_s3(model, s3_key: str, bucket: str = None) -> str:
    """
    Save model to S3.
    
    Args:
        model: Model object to save
        s3_key: S3 key for the model file
        bucket: S3 bucket name (optional, uses settings default)
        
    Returns:
        S3 URL of the saved model
    """
    if bucket is None:
        bucket = settings.AWS_S3_BUCKET
    
    try:
        logger.info(f"Saving model to s3://{bucket}/{s3_key}")
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pkl') as tmp_file:
            joblib.dump(model, tmp_file.name)
            
            # Initialize S3 client
            s3_client = boto3.client(
                's3',
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                region_name=settings.AWS_REGION
            )
            
            # Upload to S3
            s3_client.upload_file(tmp_file.name, bucket, s3_key)
            
            # Clean up
            os.unlink(tmp_file.name)
        
        s3_url = f"s3://{bucket}/{s3_key}"
        logger.info(f"Model saved successfully to {s3_url}")
        return s3_url
        
    except Exception as e:
        logger.error(f"Error saving model to S3: {e}")
        raise


def get_latest_model_version(model_prefix: str = "ml-models/career_recommender") -> str:
    """
    Get the latest model version from S3.
    
    Args:
        model_prefix: S3 key prefix for model files
        
    Returns:
        S3 key of the latest model
    """
    try:
        logger.info(f"Looking for latest model with prefix: {model_prefix}")
        
        # Initialize S3 client
        s3_client = boto3.client(
            's3',
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION
        )
        
        # List objects with prefix
        response = s3_client.list_objects_v2(
            Bucket=settings.AWS_S3_BUCKET,
            Prefix=model_prefix
        )
        
        if 'Contents' not in response or len(response['Contents']) == 0:
            logger.warning(f"No models found with prefix {model_prefix}")
            return None
        
        # Sort by last modified date
        objects = sorted(response['Contents'], key=lambda x: x['LastModified'], reverse=True)
        latest_key = objects[0]['Key']
        
        logger.info(f"Found latest model: {latest_key}")
        return latest_key
        
    except Exception as e:
        logger.error(f"Error getting latest model version: {e}")
        return None

