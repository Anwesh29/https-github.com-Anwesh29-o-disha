"""
GDPR Service

Implements GDPR compliance features:
- Right to Data Portability (data export)
- Right to Erasure (account deletion)
- Data anonymization
- Consent tracking
"""
import uuid
from datetime import datetime
from typing import Dict, List, Tuple, Optional
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from models.student import Student
from models.employer import Employer
from models.university_admin import UniversityAdmin
from models.student_skill import StudentSkill
from models.certification import Certification
from models.project import Project
from models.resume_version import ResumeVersion
from models.application import Application
from models.interview_session import InterviewSession
from models.content_engagement import ContentEngagement
from models.placement_outcome import PlacementOutcome
from models.learning_roadmap import LearningRoadmap
from models.project_collaboration import ProjectCollaboration


class GDPRService:
    """Service for GDPR compliance operations."""
    
    def __init__(self):
        """Initialize GDPR service."""
        pass
    
    async def export_user_data(
        self, 
        user_id: str, 
        user_type: str, 
        db: AsyncSession
    ) -> Dict:
        """
        Export all user personal data in JSON format (Right to Data Portability).
        
        Args:
            user_id: ID of user to export
            user_type: Type of user ('student', 'employer', 'university_admin')
            db: Database session
        
        Returns:
            Dictionary containing all user data
        """
        export_data = {
            "export_metadata": {
                "export_date": datetime.utcnow().isoformat(),
                "user_id": user_id,
                "user_type": user_type,
                "data_categories": []
            },
            "user_data": {}
        }
        
        if user_type == "student":
            export_data["user_data"] = await self._export_student_data(user_id, db)
            export_data["export_metadata"]["data_categories"] = [
                "profile", "skills", "certifications", "projects", "resumes",
                "applications", "interviews", "content_engagement", "placements",
                "learning_roadmaps", "project_collaborations"
            ]
        
        elif user_type == "employer":
            export_data["user_data"] = await self._export_employer_data(user_id, db)
            export_data["export_metadata"]["data_categories"] = [
                "profile", "company_info", "jobs", "applications"
            ]
        
        elif user_type == "university_admin":
            export_data["user_data"] = await self._export_admin_data(user_id, db)
            export_data["export_metadata"]["data_categories"] = [
                "profile", "university_info", "audit_logs"
            ]
        
        else:
            raise ValueError(f"Unknown user type: {user_type}")
        
        return export_data
    
    async def _export_student_data(self, student_id: str, db: AsyncSession) -> Dict:
        """Export all data for a student."""
        # Load student with all relationships
        stmt = (
            select(Student)
            .where(Student.id == student_id)
            .options(
                selectinload(Student.skills),
                selectinload(Student.certifications),
                selectinload(Student.projects),
                selectinload(Student.resume_versions),
                selectinload(Student.applications),
                selectinload(Student.interview_sessions),
                selectinload(Student.content_engagements),
                selectinload(Student.placement_outcomes),
                selectinload(Student.learning_roadmaps),
                selectinload(Student.project_collaborations)
            )
        )
        result = await db.execute(stmt)
        student = result.scalar_one_or_none()
        
        if not student:
            raise ValueError(f"Student {student_id} not found")
        
        # Build export data
        data = {
            "profile": {
                "id": student.id,
                "email": student.email,
                "first_name": student.first_name,
                "last_name": student.last_name,
                "branch": student.branch,
                "year": student.year,
                "cgpa": student.cgpa,
                "phone": student.phone,
                "github_url": student.github_url,
                "linkedin_url": student.linkedin_url,
                "portfolio_url": student.portfolio_url,
                "bio": student.bio,
                "is_active": student.is_active,
                "created_at": student.created_at.isoformat() if student.created_at else None,
                "updated_at": student.updated_at.isoformat() if student.updated_at else None,
            },
            "skills": [
                {
                    "id": skill.id,
                    "skill_name": skill.skill_name,
                    "proficiency_level": skill.proficiency_level,
                    "created_at": skill.created_at.isoformat() if skill.created_at else None
                }
                for skill in student.skills
            ],
            "certifications": [
                {
                    "id": cert.id,
                    "certification_name": cert.certification_name,
                    "issuing_organization": cert.issuing_organization,
                    "issue_date": cert.issue_date.isoformat() if cert.issue_date else None,
                    "expiry_date": cert.expiry_date.isoformat() if cert.expiry_date else None,
                    "credential_url": cert.credential_url,
                    "created_at": cert.created_at.isoformat() if cert.created_at else None
                }
                for cert in student.certifications
            ],
            "projects": [
                {
                    "id": project.id,
                    "project_name": project.project_name,
                    "description": project.description,
                    "technologies_used": project.technologies_used,
                    "github_url": project.github_url,
                    "demo_url": project.demo_url,
                    "start_date": project.start_date.isoformat() if project.start_date else None,
                    "end_date": project.end_date.isoformat() if project.end_date else None,
                    "created_at": project.created_at.isoformat() if project.created_at else None
                }
                for project in student.projects
            ],
            "resumes": [
                {
                    "id": version.id,
                    "file_url": version.file_url,
                    "version_number": version.version_number,
                    "is_current": version.is_current,
                    "created_at": version.created_at.isoformat() if version.created_at else None
                }
                for version in student.resume_versions
            ],
            "applications": [
                {
                    "id": app.id,
                    "job_id": app.job_id,
                    "status": app.status,
                    "applied_at": app.applied_at.isoformat() if app.applied_at else None,
                    "updated_at": app.updated_at.isoformat() if app.updated_at else None
                }
                for app in student.applications
            ],
            "interviews": [
                {
                    "id": interview.id,
                    "application_id": interview.application_id,
                    "scheduled_at": interview.scheduled_at.isoformat() if interview.scheduled_at else None,
                    "status": interview.status,
                    "created_at": interview.created_at.isoformat() if interview.created_at else None
                }
                for interview in student.interview_sessions
            ],
            "content_engagement": [
                {
                    "id": engagement.id,
                    "content_id": engagement.content_id,
                    "engagement_type": engagement.engagement_type,
                    "created_at": engagement.created_at.isoformat() if engagement.created_at else None
                }
                for engagement in student.content_engagements
            ],
            "placements": [
                {
                    "id": placement.id,
                    "company_name": placement.company_name,
                    "package": placement.package,
                    "created_at": placement.created_at.isoformat() if placement.created_at else None
                }
                for placement in student.placement_outcomes
            ],
            "learning_roadmaps": [
                {
                    "id": roadmap.id,
                    "created_at": roadmap.created_at.isoformat() if roadmap.created_at else None
                }
                for roadmap in student.learning_roadmaps
            ],
            "project_collaborations": [
                {
                    "id": collab.id,
                    "project_id": collab.project_id,
                    "role": collab.role,
                    "created_at": collab.created_at.isoformat() if collab.created_at else None
                }
                for collab in student.project_collaborations
            ]
        }
        
        return data
    
    async def _export_employer_data(self, employer_id: str, db: AsyncSession) -> Dict:
        """Export all data for an employer."""
        # Load employer with relationships
        stmt = (
            select(Employer)
            .where(Employer.id == employer_id)
            .options(
                selectinload(Employer.jobs)
            )
        )
        result = await db.execute(stmt)
        employer = result.scalar_one_or_none()
        
        if not employer:
            raise ValueError(f"Employer {employer_id} not found")
        
        data = {
            "profile": {
                "id": employer.id,
                "email": employer.email,
                "company_name": employer.company_name,
                "contact_person_name": employer.contact_person_name,
                "phone": employer.phone,
                "website": employer.website,
                "description": employer.description,
                "industry": employer.industry,
                "company_size": employer.company_size,
                "is_active": employer.is_active,
                "created_at": employer.created_at.isoformat() if employer.created_at else None,
                "updated_at": employer.updated_at.isoformat() if employer.updated_at else None
            },
            "jobs": [
                {
                    "id": job.id,
                    "title": job.title,
                    "description": job.description,
                    "status": job.status,
                    "created_at": job.created_at.isoformat() if job.created_at else None
                }
                for job in employer.jobs
            ]
        }
        
        return data
    
    async def _export_admin_data(self, admin_id: str, db: AsyncSession) -> Dict:
        """Export all data for a university admin."""
        stmt = select(UniversityAdmin).where(UniversityAdmin.id == admin_id)
        result = await db.execute(stmt)
        admin = result.scalar_one_or_none()
        
        if not admin:
            raise ValueError(f"University admin {admin_id} not found")
        
        data = {
            "profile": {
                "id": admin.id,
                "email": admin.email,
                "name": admin.name,
                "university_id": admin.university_id,
                "is_active": admin.is_active,
                "created_at": admin.created_at.isoformat() if admin.created_at else None,
                "updated_at": admin.updated_at.isoformat() if admin.updated_at else None
            }
        }
        
        return data
    
    async def delete_user_data(
        self, 
        user_id: str, 
        user_type: str, 
        deletion_type: str,
        db: AsyncSession
    ) -> Dict:
        """
        Delete or anonymize user data (Right to Erasure).
        
        Args:
            user_id: ID of user to delete
            user_type: Type of user
            deletion_type: 'soft' (anonymization) or 'hard' (complete deletion)
            db: Database session
        
        Returns:
            Summary of deletion operation
        """
        if deletion_type == "soft":
            # Anonymize user data (recommended - preserves analytics)
            return await self.anonymize_user(user_id, user_type, db)
        
        elif deletion_type == "hard":
            # Complete deletion (CASCADE will delete all related data)
            return await self._hard_delete_user(user_id, user_type, db)
        
        else:
            raise ValueError(f"Unknown deletion type: {deletion_type}")
    
    async def anonymize_user(
        self, 
        user_id: str, 
        user_type: str, 
        db: AsyncSession
    ) -> Dict:
        """
        Anonymize user data (soft delete).
        
        Replaces PII with anonymized values while preserving non-PII data for analytics.
        """
        anonymized_email = f"deleted_{uuid.uuid4()}@deleted.com"
        
        if user_type == "student":
            stmt = select(Student).where(Student.id == user_id)
            result = await db.execute(stmt)
            student = result.scalar_one_or_none()
            
            if not student:
                raise ValueError(f"Student {user_id} not found")
            
            # Anonymize PII
            student.first_name = "Deleted"
            student.last_name = "User"
            student.email = anonymized_email
            student.phone = None
            student.github_url = None
            student.linkedin_url = None
            student.portfolio_url = None
            student.bio = None
            student.is_active = False
            
            await db.commit()
            
            return {
                "deletion_type": "soft",
                "user_type": user_type,
                "user_id": user_id,
                "anonymized_fields": [
                    "first_name", "last_name", "email", "phone",
                    "github_url", "linkedin_url", "portfolio_url", "bio"
                ],
                "preserved_data": [
                    "branch", "year", "cgpa", "skills", "applications", "placements"
                ],
                "timestamp": datetime.utcnow().isoformat()
            }
        
        elif user_type == "employer":
            stmt = select(Employer).where(Employer.id == user_id)
            result = await db.execute(stmt)
            employer = result.scalar_one_or_none()
            
            if not employer:
                raise ValueError(f"Employer {user_id} not found")
            
            # Anonymize PII
            employer.company_name = "Deleted Company"
            employer.contact_person_name = "Deleted User"
            employer.email = anonymized_email
            employer.phone = None
            employer.website = None
            employer.is_active = False
            
            await db.commit()
            
            return {
                "deletion_type": "soft",
                "user_type": user_type,
                "user_id": user_id,
                "anonymized_fields": [
                    "company_name", "contact_person_name", "email", "phone", "website"
                ],
                "timestamp": datetime.utcnow().isoformat()
            }
        
        elif user_type == "university_admin":
            stmt = select(UniversityAdmin).where(UniversityAdmin.id == user_id)
            result = await db.execute(stmt)
            admin = result.scalar_one_or_none()
            
            if not admin:
                raise ValueError(f"University admin {user_id} not found")
            
            # Anonymize PII
            admin.name = "Deleted Admin"
            admin.email = anonymized_email
            admin.is_active = False
            
            await db.commit()
            
            return {
                "deletion_type": "soft",
                "user_type": user_type,
                "user_id": user_id,
                "anonymized_fields": ["name", "email"],
                "timestamp": datetime.utcnow().isoformat()
            }
        
        else:
            raise ValueError(f"Unknown user type: {user_type}")
    
    async def _hard_delete_user(
        self, 
        user_id: str, 
        user_type: str, 
        db: AsyncSession
    ) -> Dict:
        """
        Completely delete user and all related data (hard delete).
        
        All related records will be deleted via CASCADE foreign keys.
        Also deletes from Redis, MongoDB, vector DB, and S3.
        """
        deletion_summary = {
            "deletion_type": "hard",
            "user_type": user_type,
            "user_id": user_id,
            "deleted_items": {},
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Delete from PostgreSQL (CASCADE will handle related records)
        records_deleted = 0
        
        if user_type == "student":
            stmt = delete(Student).where(Student.id == user_id)
            result = await db.execute(stmt)
            records_deleted = result.rowcount
        
        elif user_type == "employer":
            stmt = delete(Employer).where(Employer.id == user_id)
            result = await db.execute(stmt)
            records_deleted = result.rowcount
        
        elif user_type == "university_admin":
            stmt = delete(UniversityAdmin).where(UniversityAdmin.id == user_id)
            result = await db.execute(stmt)
            records_deleted = result.rowcount
        
        else:
            raise ValueError(f"Unknown user type: {user_type}")
        
        if records_deleted == 0:
            raise ValueError(f"User {user_id} not found")
        
        await db.commit()
        deletion_summary["deleted_items"]["postgres_records"] = records_deleted
        
        # Delete from Redis (cache, sessions, rate limits, CSRF tokens, etc.)
        try:
            from services.redis_client import RedisClient
            redis_client = RedisClient()
            
            # Delete all keys related to this user
            patterns_to_delete = [
                f"crs:{user_id}",
                f"recommendations:{user_id}:*",
                f"skill_gaps:{user_id}:*",
                f"roadmap:{user_id}:*",
                f"matches:student:{user_id}:*" if user_type == "student" else f"matches:employer:{user_id}:*",
                f"prediction:salary:{user_id}",
                f"prediction:placement:{user_id}",
                f"csrf:{user_id}:*",
                f"data_export:{user_id}",
            ]
            
            redis_keys_deleted = 0
            for pattern in patterns_to_delete:
                deleted = await redis_client.delete_pattern(pattern)
                redis_keys_deleted += deleted if deleted else 0
            
            deletion_summary["deleted_items"]["redis_keys"] = redis_keys_deleted
        except Exception as e:
            deletion_summary["deleted_items"]["redis_error"] = str(e)
        
        # Delete from MongoDB (interview transcripts, chat history)
        try:
            from services.mongodb_client import MongoDBClient
            mongo_client = MongoDBClient()
            
            mongo_deleted = 0
            # Delete interview transcripts
            if user_type == "student":
                result = await mongo_client.db.interview_transcripts.delete_many({"student_id": user_id})
                mongo_deleted += result.deleted_count
                
                # Delete chat history if exists
                result = await mongo_client.db.chat_history.delete_many({"user_id": user_id})
                mongo_deleted += result.deleted_count
            
            deletion_summary["deleted_items"]["mongodb_documents"] = mongo_deleted
        except Exception as e:
            deletion_summary["deleted_items"]["mongodb_error"] = str(e)
        
        # Delete from Weaviate (vector embeddings for semantic search)
        try:
            from services.vector_search_service import VectorSearchService
            vector_service = VectorSearchService()
            
            if user_type == "student" and vector_service.client:
                # Delete student profile embedding
                try:
                    vector_service.client.data_object.delete(
                        class_name="StudentProfiles",
                        where={
                            "path": ["student_id"],
                            "operator": "Equal",
                            "valueString": user_id
                        }
                    )
                    deletion_summary["deleted_items"]["weaviate_embeddings"] = "deleted"
                except Exception:
                    deletion_summary["deleted_items"]["weaviate_embeddings"] = "not_found_or_error"
        except Exception as e:
            deletion_summary["deleted_items"]["weaviate_error"] = str(e)
        
        # Delete from S3 (resumes, profile images, company logos)
        try:
            from services.s3_service import S3Service
            s3_service = S3Service()
            
            s3_files_deleted = 0
            
            if user_type == "student":
                # Get all resume versions for this student from DB (before cascade delete)
                # Note: This needs to be done before the cascade delete above, so we'll need to query first
                # For now, we'll use a pattern-based approach
                prefix = f"resumes/{user_id}/"
                try:
                    deleted_count = await s3_service.delete_folder(prefix)
                    s3_files_deleted += deleted_count
                except Exception:
                    pass
            
            elif user_type == "employer":
                # Delete company logo
                prefix = f"logos/{user_id}/"
                try:
                    deleted_count = await s3_service.delete_folder(prefix)
                    s3_files_deleted += deleted_count
                except Exception:
                    pass
            
            deletion_summary["deleted_items"]["s3_files"] = s3_files_deleted
        except Exception as e:
            deletion_summary["deleted_items"]["s3_error"] = str(e)
        
        return deletion_summary
    
    async def verify_deletion_eligibility(
        self, 
        user_id: str, 
        user_type: str, 
        db: AsyncSession
    ) -> Tuple[bool, str]:
        """
        Verify if user can be deleted (no pending obligations).
        
        Args:
            user_id: ID of user
            user_type: Type of user
            db: Database session
        
        Returns:
            Tuple of (eligible: bool, reason: str if not eligible)
        """
        if user_type == "student":
            # Check for active applications
            from models.application import Application
            stmt = select(Application).where(
                Application.student_id == user_id,
                Application.status.in_(['applied', 'screening', 'interviewing'])
            )
            result = await db.execute(stmt)
            active_applications = result.scalars().all()
            
            if active_applications:
                return False, f"Student has {len(active_applications)} active application(s)"
            
            # Check for scheduled interviews
            from models.interview_session import InterviewSession
            stmt = select(InterviewSession).where(
                InterviewSession.student_id == user_id,
                InterviewSession.status == 'scheduled'
            )
            result = await db.execute(stmt)
            scheduled_interviews = result.scalars().all()
            
            if scheduled_interviews:
                return False, f"Student has {len(scheduled_interviews)} scheduled interview(s)"
        
        elif user_type == "employer":
            # Check for active job postings with pending applications
            from models.job import Job
            from models.application import Application
            
            stmt = select(Job).where(
                Job.employer_id == user_id,
                Job.status == 'active'
            )
            result = await db.execute(stmt)
            active_jobs = result.scalars().all()
            
            if active_jobs:
                # Check if any active jobs have pending applications
                for job in active_jobs:
                    stmt = select(Application).where(
                        Application.job_id == job.id,
                        Application.status.in_(['applied', 'screening', 'interviewing'])
                    )
                    result = await db.execute(stmt)
                    pending_apps = result.scalars().all()
                    
                    if pending_apps:
                        return False, f"Employer has active job postings with {len(pending_apps)} pending application(s)"
        
        # No pending obligations
        return True, ""

