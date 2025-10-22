"""
GDPR Router

Implements GDPR compliance endpoints:
- GET /api/gdpr/export - Export all user data (Right to Data Portability)
- POST /api/gdpr/delete-account - Delete account (Right to Erasure)
- GET /api/gdpr/data-summary - View data summary
"""
import json
from datetime import datetime
from typing import Dict, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from database import get_db
from core.deps import get_current_user
from services.gdpr_service import GDPRService
from services.analytics_service import AnalyticsService
from services.redis_client import RedisClient
from core.security import verify_password


router = APIRouter(prefix="/api/gdpr", tags=["GDPR"])

gdpr_service = GDPRService()
analytics_service = AnalyticsService()
redis_client = RedisClient()


class DeleteAccountRequest(BaseModel):
    """Request for account deletion."""
    password: str
    deletion_type: str = "soft"  # 'soft' (anonymization) or 'hard' (complete deletion)
    confirmation: bool = False  # User must explicitly confirm


class DataSummaryResponse(BaseModel):
    """Response for data summary."""
    user_id: str
    user_type: str
    data_counts: Dict[str, int]
    total_records: int


@router.get("/export")
async def export_user_data(
    current_user: Dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Export all user data in JSON format (Right to Data Portability).
    
    Rate limit: 1 export per hour per user.
    """
    try:
        user_id = current_user["id"]
        user_type = current_user["user_type"]
        
        # Check rate limit (1 export per hour)
        rate_limit_key = f"data_export:{user_id}"
        last_export = await redis_client.get(rate_limit_key)
        
        if last_export:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Data export rate limit exceeded. You can export data once per hour."
            )
        
        # Export user data
        export_data = await gdpr_service.export_user_data(user_id, user_type, db)
        
        # Log export in audit trail
        await analytics_service.log_data_export(
            user_id=user_id,
            export_type="full_export",
            record_count=len(export_data.get("user_data", {})),
            ip_address=current_user.get("ip_address", "unknown")
        )
        
        # Set rate limit (1 hour)
        await redis_client.setex(rate_limit_key, 3600, "1")
        
        # Generate filename
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        filename = f"{user_type}_{user_id}_data_export_{timestamp}.json"
        
        # Return as downloadable JSON file
        json_content = json.dumps(export_data, indent=2, ensure_ascii=False)
        
        return Response(
            content=json_content,
            media_type="application/json",
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"'
            }
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to export user data: {str(e)}"
        )


@router.post("/delete-account")
async def delete_account(
    request: DeleteAccountRequest,
    current_user: Dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete user account (Right to Erasure).
    
    Requires password confirmation and explicit confirmation flag.
    Supports soft delete (anonymization) or hard delete (complete removal).
    """
    try:
        user_id = current_user["id"]
        user_type = current_user["user_type"]
        
        # Verify password for security
        if user_type == "student":
            from models.student import Student
            from sqlalchemy import select
            
            stmt = select(Student).where(Student.id == user_id)
            result = await db.execute(stmt)
            user = result.scalar_one_or_none()
        
        elif user_type == "employer":
            from models.employer import Employer
            from sqlalchemy import select
            
            stmt = select(Employer).where(Employer.id == user_id)
            result = await db.execute(stmt)
            user = result.scalar_one_or_none()
        
        elif user_type == "university_admin":
            from models.university_admin import UniversityAdmin
            from sqlalchemy import select
            
            stmt = select(UniversityAdmin).where(UniversityAdmin.id == user_id)
            result = await db.execute(stmt)
            user = result.scalar_one_or_none()
        
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid user type"
            )
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Verify password
        if not verify_password(request.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect password"
            )
        
        # Check confirmation flag
        if not request.confirmation:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Account deletion must be explicitly confirmed"
            )
        
        # Verify deletion eligibility
        is_eligible, reason = await gdpr_service.verify_deletion_eligibility(
            user_id, user_type, db
        )
        
        if not is_eligible:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Account cannot be deleted: {reason}"
            )
        
        # Log deletion BEFORE deleting user (audit trail)
        await analytics_service.log_data_deletion(
            user_id=user_id,
            deletion_type=request.deletion_type,
            record_count=1,
            ip_address=current_user.get("ip_address", "unknown")
        )
        
        # Invalidate all refresh tokens for this user
        try:
            from models.refresh_token import RefreshToken
            from sqlalchemy import or_
            
            result = await db.execute(
                select(RefreshToken).where(
                    or_(
                        RefreshToken.student_id == user_id if user_type == "student" else False,
                        RefreshToken.employer_id == user_id if user_type == "employer" else False,
                        RefreshToken.university_admin_id == user_id if user_type == "university_admin" else False
                    )
                )
            )
            all_tokens = result.scalars().all()
            for token in all_tokens:
                token.family_invalidated = True
            await db.commit()
        except Exception as e:
            print(f"Error invalidating refresh tokens: {e}")
        
        # Purge all CSRF tokens for this user
        try:
            from middleware.csrf_middleware import CSRFProtectionMiddleware
            csrf_middleware = CSRFProtectionMiddleware(app=None)
            await csrf_middleware.invalidate_all_csrf_tokens(user_id)
        except Exception as e:
            print(f"Error purging CSRF tokens: {e}")
        
        # Delete user data from all stores
        deletion_summary = await gdpr_service.delete_user_data(
            user_id, user_type, request.deletion_type, db
        )
        
        return {
            "message": "Account deleted successfully" if request.deletion_type == "hard" 
                      else "Account anonymized successfully",
            "deletion_summary": deletion_summary,
            "note": "You have been logged out on all devices. Your data has been processed according to your request."
        }
    
    except HTTPException:
        raise
    except Exception as e:
        # Rollback on error
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete account: {str(e)}"
        )


@router.get("/data-summary", response_model=DataSummaryResponse)
async def get_data_summary(
    current_user: Dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get summary of user's data (faster than full export).
    
    Shows count of records in each category.
    """
    try:
        user_id = current_user["id"]
        user_type = current_user["user_type"]
        
        data_counts = {}
        total_records = 0
        
        if user_type == "student":
            from models.student import Student
            from models.student_skill import StudentSkill
            from models.student_certification import StudentCertification
            from models.student_project import StudentProject
            from models.resume_version import ResumeVersion
            from models.application import Application
            from models.interview_session import InterviewSession
            from sqlalchemy import select, func
            
            # Count records in each category
            stmt = select(func.count(StudentSkill.id)).where(StudentSkill.student_id == user_id)
            skills_count = (await db.execute(stmt)).scalar() or 0
            
            stmt = select(func.count(StudentCertification.id)).where(StudentCertification.student_id == user_id)
            certs_count = (await db.execute(stmt)).scalar() or 0
            
            stmt = select(func.count(StudentProject.id)).where(StudentProject.student_id == user_id)
            projects_count = (await db.execute(stmt)).scalar() or 0
            
            stmt = select(func.count(ResumeVersion.id)).where(ResumeVersion.student_id == user_id)
            resumes_count = (await db.execute(stmt)).scalar() or 0
            
            stmt = select(func.count(Application.id)).where(Application.student_id == user_id)
            applications_count = (await db.execute(stmt)).scalar() or 0
            
            stmt = select(func.count(InterviewSession.id)).where(InterviewSession.student_id == user_id)
            interviews_count = (await db.execute(stmt)).scalar() or 0
            
            data_counts = {
                "skills": skills_count,
                "certifications": certs_count,
                "projects": projects_count,
                "resumes": resumes_count,
                "applications": applications_count,
                "interviews": interviews_count
            }
            
            total_records = sum(data_counts.values()) + 1  # +1 for profile
        
        elif user_type == "employer":
            from models.job import Job
            from sqlalchemy import select, func
            
            stmt = select(func.count(Job.id)).where(Job.employer_id == user_id)
            jobs_count = (await db.execute(stmt)).scalar() or 0
            
            data_counts = {
                "jobs": jobs_count
            }
            
            total_records = jobs_count + 1  # +1 for profile
        
        elif user_type == "university_admin":
            data_counts = {}
            total_records = 1  # Just profile
        
        return DataSummaryResponse(
            user_id=user_id,
            user_type=user_type,
            data_counts=data_counts,
            total_records=total_records
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get data summary: {str(e)}"
        )

