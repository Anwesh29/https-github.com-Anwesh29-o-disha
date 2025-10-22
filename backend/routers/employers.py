"""
Employer profile management router.
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from datetime import datetime
import logging
from typing import List

from database import get_db
from models import Employer, Job
from schemas.employer import (
    EmployerProfileResponse,
    EmployerProfileUpdate,
    LogoUploadResponse,
)
from schemas.job import JobResponse
from core.deps import get_current_employer
from services import S3Service, RedisClient


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/employers", tags=["Employers"])

# Initialize services
s3_service = S3Service()
redis_client = RedisClient()


@router.get("/me/profile", response_model=EmployerProfileResponse)
async def get_my_profile(
    current_employer: Employer = Depends(get_current_employer),
    db: AsyncSession = Depends(get_db)
) -> EmployerProfileResponse:
    """
    Get complete employer profile with job statistics.
    """
    # Calculate statistics
    total_jobs = len(current_employer.jobs) if current_employer.jobs else 0
    active_jobs = sum(1 for job in (current_employer.jobs or []) if job.status == 'active')
    total_applications = sum(job.applications_count for job in (current_employer.jobs or []))
    
    # Build response
    response_data = {
        **current_employer.__dict__,
        "total_jobs_posted": total_jobs,
        "active_jobs_count": active_jobs,
        "total_applications_received": total_applications,
    }
    
    return EmployerProfileResponse.model_validate(response_data)


@router.put("/me/profile", response_model=EmployerProfileResponse)
async def update_my_profile(
    profile_data: EmployerProfileUpdate,
    current_employer: Employer = Depends(get_current_employer),
    db: AsyncSession = Depends(get_db)
) -> EmployerProfileResponse:
    """
    Update employer profile information.
    """
    # Update only provided fields
    update_dict = profile_data.model_dump(exclude_unset=True)
    
    for field, value in update_dict.items():
        setattr(current_employer, field, value)
    
    # Update timestamp
    current_employer.updated_at = datetime.utcnow()
    
    # Commit changes
    await db.commit()
    await db.refresh(current_employer)
    
    # Invalidate employer cache
    try:
        await redis_client.delete(f"employer:{current_employer.id}")
    except Exception as e:
        logger.error(f"Failed to invalidate employer cache: {e}")
    
    # Calculate statistics for response
    total_jobs = len(current_employer.jobs) if current_employer.jobs else 0
    active_jobs = sum(1 for job in (current_employer.jobs or []) if job.status == 'active')
    total_applications = sum(job.applications_count for job in (current_employer.jobs or []))
    
    response_data = {
        **current_employer.__dict__,
        "total_jobs_posted": total_jobs,
        "active_jobs_count": active_jobs,
        "total_applications_received": total_applications,
    }
    
    return EmployerProfileResponse.model_validate(response_data)


@router.post("/me/logo", response_model=LogoUploadResponse)
async def upload_logo(
    file: UploadFile = File(...),
    current_employer: Employer = Depends(get_current_employer),
    db: AsyncSession = Depends(get_db)
) -> LogoUploadResponse:
    """
    Upload company logo.
    """
    # Validate file type
    allowed_types = ["image/jpeg", "image/png", "image/jpg"]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file type. Only JPEG and PNG images are allowed."
        )
    
    # Validate file size (max 2MB)
    contents = await file.read()
    if len(contents) > 2 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File size too large. Maximum size is 2MB."
        )
    
    # Reset file pointer
    await file.seek(0)
    
    try:
        # Delete old logo if exists
        if current_employer.logo_url:
            old_logo_key = current_employer.logo_url.split('/')[-1]
            await s3_service.delete_file(f"logos/{old_logo_key}")
        
        # Upload to S3
        logo_url = await s3_service.upload_file(
            file=file,
            folder="logos",
            filename=f"{current_employer.id}_{file.filename}"
        )
        
        # Update employer record
        current_employer.logo_url = logo_url
        current_employer.updated_at = datetime.utcnow()
        
        await db.commit()
        await db.refresh(current_employer)
        
        # Invalidate cache
        await redis_client.delete(f"employer:{current_employer.id}")
        
        return LogoUploadResponse(
            logo_url=logo_url,
            message="Logo uploaded successfully"
        )
        
    except Exception as e:
        logger.error(f"Logo upload failed: {e}")
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to upload logo"
        )


@router.delete("/me/logo", status_code=status.HTTP_204_NO_CONTENT)
async def delete_logo(
    current_employer: Employer = Depends(get_current_employer),
    db: AsyncSession = Depends(get_db)
) -> None:
    """
    Delete company logo.
    """
    if not current_employer.logo_url:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No logo found"
        )
    
    try:
        # Delete from S3
        logo_key = current_employer.logo_url.split('/')[-1]
        await s3_service.delete_file(f"logos/{logo_key}")
        
        # Update employer record
        current_employer.logo_url = None
        current_employer.updated_at = datetime.utcnow()
        
        await db.commit()
        
        # Invalidate cache
        await redis_client.delete(f"employer:{current_employer.id}")
        
    except Exception as e:
        logger.error(f"Logo deletion failed: {e}")
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete logo"
        )


@router.get("/me/jobs", response_model=List[JobResponse])
async def get_employer_jobs(
    current_employer: Employer = Depends(get_current_employer),
    db: AsyncSession = Depends(get_db)
) -> List[JobResponse]:
    """
    Get employer's own job postings (all statuses).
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

