"""
S3Service for handling file uploads to AWS S3.
"""

import boto3
from botocore.exceptions import ClientError
from uuid import uuid4
import logging
from urllib.parse import urlparse
from starlette.concurrency import run_in_threadpool
from config import settings


logger = logging.getLogger(__name__)


class S3Service:
    """Service for managing file uploads to AWS S3."""
    
    def __init__(self):
        """Initialize S3 client with credentials from settings."""
        self.s3_client = boto3.client(
            's3',
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION
        )
        self.bucket_name = settings.AWS_S3_BUCKET
    
    async def upload_file(
        self, 
        file_content: bytes, 
        filename: str, 
        content_type: str, 
        folder: str = "resumes"
    ) -> str:
        """
        Upload file to S3 and return the URL.
        
        Args:
            file_content: File content as bytes
            filename: Original filename
            content_type: MIME type of the file
            folder: S3 folder/prefix for organization
            
        Returns:
            str: S3 URL of the uploaded file
        """
        try:
            # Generate unique filename
            unique_filename = f"{folder}/{uuid4()}_{filename}"
            
            # Upload to S3 using threadpool to avoid blocking event loop
            await run_in_threadpool(
                self.s3_client.put_object,
                Bucket=self.bucket_name,
                Key=unique_filename,
                Body=file_content,
                ContentType=content_type
            )
            
            # Return S3 URL
            s3_url = f"https://{self.bucket_name}.s3.{settings.AWS_REGION}.amazonaws.com/{unique_filename}"
            logger.info(f"File uploaded successfully to {s3_url}")
            return s3_url
            
        except ClientError as e:
            logger.error(f"Error uploading file to S3: {e}")
            raise
    
    async def delete_file(self, file_url: str) -> bool:
        """
        Delete file from S3.
        
        Args:
            file_url: S3 URL of the file to delete
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Extract key from URL using robust URL parsing
            parsed = urlparse(file_url)
            key = parsed.path.lstrip('/')
            
            # Delete from S3 using threadpool to avoid blocking event loop
            await run_in_threadpool(
                self.s3_client.delete_object,
                Bucket=self.bucket_name,
                Key=key
            )
            
            logger.info(f"File deleted successfully: {key}")
            return True
            
        except (ClientError, IndexError) as e:
            logger.error(f"Error deleting file from S3: {e}")
            return False
    
    async def get_presigned_url(self, file_url: str, expiration: int = 3600) -> str:
        """
        Generate presigned URL for temporary file access.
        
        Args:
            file_url: S3 URL of the file
            expiration: URL expiration time in seconds (default 1 hour)
            
        Returns:
            str: Presigned URL
        """
        try:
            # Extract key from URL using robust URL parsing
            parsed = urlparse(file_url)
            key = parsed.path.lstrip('/')
            
            # Generate presigned URL using threadpool to avoid blocking event loop
            presigned_url = await run_in_threadpool(
                self.s3_client.generate_presigned_url,
                'get_object',
                Params={'Bucket': self.bucket_name, 'Key': key},
                ExpiresIn=expiration
            )
            
            return presigned_url
            
        except (ClientError, IndexError) as e:
            logger.error(f"Error generating presigned URL: {e}")
            raise

