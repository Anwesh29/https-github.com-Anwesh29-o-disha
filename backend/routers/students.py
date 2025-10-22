"""
Student profile management router with CRUD endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime
import logging
from typing import Dict

from database import get_db
from models import Student, StudentSkill, Certification, Project, ResumeVersion
from schemas.student import (
    StudentProfileResponse,
    StudentProfileUpdate,
    StudentSkillCreate,
    StudentSkillResponse,
    CertificationCreate,
    CertificationResponse,
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
    ResumeUploadResponse,
)
from schemas.project import (
    GitHubSyncRequest,
    GitHubSyncResponse,
)
from schemas.resume import (
    ResumeVersionCreate,
    ResumeVersionResponse,
    ATSScoreResponse,
    ResumeAnalysisResponse,
    ResumeBuilderRequest,
    ResumeBuilderResponse,
    ResumeABTestingResponse,
)
from core.deps import get_current_student
from services import (
    S3Service, 
    ResumeParser, 
    RedisClient,
    EnhancedResumeParser,
    ATSScorer,
    ResumeQualityAnalyzer,
    ResumeBuilder,
    GitHubIntegrationService,
)
from services.file_validation_service import FileValidationService
from services.analytics_service import AnalyticsService
from tasks import calculate_crs_task, calculate_student_matches_task

# PDF and DOCX parsing
try:
    import PyPDF2
    import io
except ImportError:
    PyPDF2 = None

try:
    import docx
except ImportError:
    docx = None


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/students", tags=["Students"])

# Initialize services
s3_service = S3Service()
resume_parser = ResumeParser()
redis_client = RedisClient()
enhanced_parser = EnhancedResumeParser()
ats_scorer = ATSScorer()
quality_analyzer = ResumeQualityAnalyzer()
resume_builder = ResumeBuilder()
github_service = GitHubIntegrationService()
file_validation_service = FileValidationService()
analytics_service = AnalyticsService()


async def _trigger_profile_update_tasks(student_id: str) -> None:
    """
    Trigger profile-related updates after profile changes
    
    Invalidates cache and enqueues background tasks for CRS, recommendations, and matches
    """
    try:
        # Invalidate CRS cache
        await redis_client.delete(f"crs:{student_id}")
        
        # Invalidate recommendation cache (all variants)
        await redis_client.delete_pattern(f"recommendations:{student_id}:*")
        
        # Invalidate skill gap cache (all variants)
        await redis_client.delete_pattern(f"skill_gaps:{student_id}:*")
        
        # Invalidate roadmap cache (all variants)
        await redis_client.delete_pattern(f"roadmap:{student_id}:*")
        
        # Invalidate match caches
        await redis_client.delete_pattern(f"matches:student:{student_id}:*")
        
        # Invalidate prediction caches
        await redis_client.delete(f"prediction:salary:{student_id}")
        await redis_client.delete(f"prediction:placement:{student_id}")
        
        # Invalidate semantic search cache
        # Invalidate any cached semantic search results involving this student
        await redis_client.delete_pattern("search:semantic:*:*:students:*")
        
        # Enqueue Celery task for CRS recalculation
        calculate_crs_task.delay(student_id)
        
        # Enqueue Celery task for match recalculation
        calculate_student_matches_task.delay(student_id)
        
        # Enqueue Celery task for embedding regeneration in Weaviate
        from tasks import generate_student_embedding_task
        generate_student_embedding_task.delay(student_id)
    except Exception as e:
        logger.error(f"Failed to trigger profile update tasks: {e}")


@router.get("/me/profile", response_model=StudentProfileResponse)
async def get_my_profile(
    current_student: Student = Depends(get_current_student)
) -> StudentProfileResponse:
    """
    Get complete student profile with skills, certifications, and projects.
    The current_student dependency ensures relationships are eager-loaded.
    """
    return StudentProfileResponse.model_validate(current_student)


@router.put("/me/profile", response_model=StudentProfileResponse)
async def update_my_profile(
    profile_data: StudentProfileUpdate,
    request: Request,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
) -> StudentProfileResponse:
    """
    Update student profile information.
    """
    # Capture before state for audit logging
    before_values = {
        field: getattr(current_student, field) 
        for field in profile_data.model_dump(exclude_unset=True).keys()
    }
    
    # Update only provided fields
    update_dict = profile_data.model_dump(exclude_unset=True)
    
    for field, value in update_dict.items():
        setattr(current_student, field, value)
    
    # Update timestamp
    current_student.updated_at = datetime.utcnow()
    
    # Commit changes
    await db.commit()
    await db.refresh(current_student)
    
    # Log profile changes for audit trail (log each field individually)
    ip_address = request.client.host if request.client else "unknown"
    for field, new_value in update_dict.items():
        await analytics_service.log_profile_change(
            user_id=current_student.id,
            user_type="student",
            field_changed=field,
            old_value=before_values.get(field),
            new_value=new_value,
            ip_address=ip_address
        )
    
    # Trigger CRS recalculation
    await _trigger_profile_update_tasks(current_student.id)
    
    return StudentProfileResponse.model_validate(current_student)


@router.get("/{student_id}/profile", response_model=StudentProfileResponse)
async def get_student_profile(
    student_id: str,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
) -> StudentProfileResponse:
    """
    Get student profile by ID. Students can only view their own profile.
    """
    # Permission check: students can only access their own profile
    if current_student.id != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only access your own profile"
        )
    
    # Load student by student_id
    stmt = select(Student).where(Student.id == student_id)
    result = await db.execute(stmt)
    student = result.scalar_one_or_none()
    
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )
    
    return StudentProfileResponse.model_validate(student)


@router.put("/{student_id}/profile", response_model=StudentProfileResponse)
async def update_student_profile(
    student_id: str,
    profile_data: StudentProfileUpdate,
    request: Request,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
) -> StudentProfileResponse:
    """
    Update student profile by ID. Students can only update their own profile.
    """
    # Permission check: students can only update their own profile
    if current_student.id != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own profile"
        )
    
    # Load student by student_id
    stmt = select(Student).where(Student.id == student_id)
    result = await db.execute(stmt)
    student = result.scalar_one_or_none()
    
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )
    
    # Capture before state for audit logging
    update_dict = profile_data.model_dump(exclude_unset=True)
    before_values = {
        field: getattr(student, field) 
        for field in update_dict.keys()
    }
    
    # Update only provided fields
    for field, value in update_dict.items():
        setattr(student, field, value)
    
    # Update timestamp
    student.updated_at = datetime.utcnow()
    
    # Commit changes
    await db.commit()
    await db.refresh(student)
    
    # Log profile changes for audit trail (log each field individually)
    ip_address = request.client.host if request.client else "unknown"
    for field, new_value in update_dict.items():
        await analytics_service.log_profile_change(
            user_id=student.id,
            user_type="student",
            field_changed=field,
            old_value=before_values.get(field),
            new_value=new_value,
            ip_address=ip_address
        )
    
    # Trigger CRS recalculation
    await _trigger_profile_update_tasks(student.id)
    
    return StudentProfileResponse.model_validate(student)


# Skill Management Endpoints
@router.post("/me/skills", response_model=StudentSkillResponse, status_code=status.HTTP_201_CREATED)
async def add_skill(
    skill_data: StudentSkillCreate,
    request: Request,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
) -> StudentSkillResponse:
    """
    Add a new skill to student profile.
    """
    # Normalize skill name: trim whitespace and convert to title case for consistency
    normalized_skill_name = skill_data.skill_name.strip()
    
    # Check if skill already exists (case-insensitive)
    stmt = select(StudentSkill).where(
        StudentSkill.student_id == current_student.id,
        func.lower(StudentSkill.skill_name) == func.lower(normalized_skill_name)
    )
    result = await db.execute(stmt)
    existing_skill = result.scalar_one_or_none()
    
    if existing_skill:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Skill already exists"
        )
    
    # Create new skill with normalized name
    new_skill = StudentSkill(
        student_id=current_student.id,
        skill_name=normalized_skill_name,
        proficiency_level=skill_data.proficiency_level,
        years_of_experience=skill_data.years_of_experience,
        source="self_reported"
    )
    
    db.add(new_skill)
    await db.commit()
    await db.refresh(new_skill)
    
    # Log skill addition for audit trail
    ip_address = request.client.host if request.client else "unknown"
    await analytics_service.log_profile_change(
        user_id=current_student.id,
        user_type="student",
        field_changed="skill_name",
        old_value=None,
        new_value=normalized_skill_name,
        ip_address=ip_address
    )
    
    # Trigger CRS recalculation
    await _trigger_profile_update_tasks(current_student.id)
    
    return StudentSkillResponse.model_validate(new_skill)


@router.put("/me/skills/{skill_id}", response_model=StudentSkillResponse)
async def update_skill(
    skill_id: str,
    skill_data: StudentSkillCreate,
    request: Request,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
) -> StudentSkillResponse:
    """
    Update an existing skill.
    """
    # Query skill by id and student_id to ensure ownership
    stmt = select(StudentSkill).where(
        StudentSkill.id == skill_id,
        StudentSkill.student_id == current_student.id
    )
    result = await db.execute(stmt)
    skill = result.scalar_one_or_none()
    
    if not skill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Skill not found"
        )
    
    # Capture before state for audit logging
    before_values = {
        "skill_name": skill.skill_name,
        "proficiency_level": skill.proficiency_level,
        "years_of_experience": skill.years_of_experience
    }
    
    # Normalize skill name: trim whitespace and convert to title case for consistency
    normalized_skill_name = skill_data.skill_name.strip()
    
    # Check if another skill with the same name exists (case-insensitive, excluding current skill)
    check_stmt = select(StudentSkill).where(
        StudentSkill.student_id == current_student.id,
        StudentSkill.id != skill_id,
        func.lower(StudentSkill.skill_name) == func.lower(normalized_skill_name)
    )
    check_result = await db.execute(check_stmt)
    duplicate_skill = check_result.scalar_one_or_none()
    
    if duplicate_skill:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A skill with this name already exists"
        )
    
    # Update fields with normalized name
    skill.skill_name = normalized_skill_name
    skill.proficiency_level = skill_data.proficiency_level
    skill.years_of_experience = skill_data.years_of_experience
    skill.updated_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(skill)
    
    # Log skill update for audit trail (log each changed field)
    ip_address = request.client.host if request.client else "unknown"
    if before_values["skill_name"] != normalized_skill_name:
        await analytics_service.log_profile_change(
            user_id=current_student.id,
            user_type="student",
            field_changed="skill_name",
            old_value=before_values["skill_name"],
            new_value=normalized_skill_name,
            ip_address=ip_address
        )
    if before_values["proficiency_level"] != skill_data.proficiency_level:
        await analytics_service.log_profile_change(
            user_id=current_student.id,
            user_type="student",
            field_changed="proficiency_level",
            old_value=before_values["proficiency_level"],
            new_value=skill_data.proficiency_level,
            ip_address=ip_address
        )
    
    # Trigger CRS recalculation
    await _trigger_profile_update_tasks(current_student.id)
    
    return StudentSkillResponse.model_validate(skill)


@router.delete("/me/skills/{skill_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_skill(
    skill_id: str,
    request: Request,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a skill from student profile.
    """
    # Query and verify ownership
    stmt = select(StudentSkill).where(
        StudentSkill.id == skill_id,
        StudentSkill.student_id == current_student.id
    )
    result = await db.execute(stmt)
    skill = result.scalar_one_or_none()
    
    if not skill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Skill not found"
        )
    
    # Capture before state for audit logging
    skill_name = skill.skill_name
    
    await db.delete(skill)
    await db.commit()
    
    # Log skill deletion for audit trail
    ip_address = request.client.host if request.client else "unknown"
    await analytics_service.log_profile_change(
        user_id=current_student.id,
        user_type="student",
        field_changed="skill_name",
        old_value=skill_name,
        new_value=None,
        ip_address=ip_address
    )
    
    # Trigger CRS recalculation
    await _trigger_profile_update_tasks(current_student.id)


# Certification Management Endpoints
@router.post("/me/certifications", response_model=CertificationResponse, status_code=status.HTTP_201_CREATED)
async def add_certification(
    cert_data: CertificationCreate,
    request: Request,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
) -> CertificationResponse:
    """
    Add a new certification to student profile.
    """
    new_cert = Certification(
        student_id=current_student.id,
        certification_name=cert_data.certification_name,
        issuing_organization=cert_data.issuing_organization,
        issue_date=cert_data.issue_date,
        expiry_date=cert_data.expiry_date,
        credential_id=cert_data.credential_id,
        credential_url=cert_data.credential_url,
        description=cert_data.description
    )
    
    db.add(new_cert)
    await db.commit()
    await db.refresh(new_cert)
    
    # Log certification addition for audit trail
    ip_address = request.client.host if request.client else "unknown"
    await analytics_service.log_profile_change(
        user_id=current_student.id,
        user_type="student",
        field_changed="certification_name",
        old_value=None,
        new_value=cert_data.certification_name,
        ip_address=ip_address
    )
    
    # Trigger CRS recalculation
    await _trigger_profile_update_tasks(current_student.id)
    
    return CertificationResponse.model_validate(new_cert)


@router.put("/me/certifications/{cert_id}", response_model=CertificationResponse)
async def update_certification(
    cert_id: str,
    cert_data: CertificationCreate,
    request: Request,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
) -> CertificationResponse:
    """
    Update an existing certification.
    """
    stmt = select(Certification).where(
        Certification.id == cert_id,
        Certification.student_id == current_student.id
    )
    result = await db.execute(stmt)
    cert = result.scalar_one_or_none()
    
    if not cert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Certification not found"
        )
    
    # Capture before state for audit logging
    old_cert_name = cert.certification_name
    
    # Update fields
    cert.certification_name = cert_data.certification_name
    cert.issuing_organization = cert_data.issuing_organization
    cert.issue_date = cert_data.issue_date
    cert.expiry_date = cert_data.expiry_date
    cert.credential_id = cert_data.credential_id
    cert.credential_url = cert_data.credential_url
    cert.description = cert_data.description
    cert.updated_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(cert)
    
    # Log certification update for audit trail
    ip_address = request.client.host if request.client else "unknown"
    if old_cert_name != cert_data.certification_name:
        await analytics_service.log_profile_change(
            user_id=current_student.id,
            user_type="student",
            field_changed="certification_name",
            old_value=old_cert_name,
            new_value=cert_data.certification_name,
            ip_address=ip_address
        )
    
    # Trigger CRS recalculation
    await _trigger_profile_update_tasks(current_student.id)
    
    return CertificationResponse.model_validate(cert)


@router.delete("/me/certifications/{cert_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_certification(
    cert_id: str,
    request: Request,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a certification from student profile.
    """
    stmt = select(Certification).where(
        Certification.id == cert_id,
        Certification.student_id == current_student.id
    )
    result = await db.execute(stmt)
    cert = result.scalar_one_or_none()
    
    if not cert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Certification not found"
        )
    
    # Capture before state for audit logging
    cert_name = cert.certification_name
    
    await db.delete(cert)
    await db.commit()
    
    # Log certification deletion for audit trail
    ip_address = request.client.host if request.client else "unknown"
    await analytics_service.log_profile_change(
        user_id=current_student.id,
        user_type="student",
        field_changed="certification_name",
        old_value=cert_name,
        new_value=None,
        ip_address=ip_address
    )
    
    # Trigger CRS recalculation
    await _trigger_profile_update_tasks(current_student.id)


# Project Management Endpoints
@router.post("/me/projects", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def add_project(
    project_data: ProjectCreate,
    request: Request,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
) -> ProjectResponse:
    """
    Add a new project to student profile.
    If template_id is provided, increments the template's usage_count.
    """
    # If created from a template, increment the template's usage count
    if project_data.template_id:
        try:
            from models.project_template import ProjectTemplate
            import uuid
            
            template_uuid = uuid.UUID(project_data.template_id)
            template_stmt = select(ProjectTemplate).where(ProjectTemplate.id == template_uuid)
            template_result = await db.execute(template_stmt)
            template = template_result.scalar_one_or_none()
            
            if template:
                template.usage_count += 1
                # No need to explicitly commit here; will commit with the project
        except ValueError:
            # Invalid UUID format - just log and continue without incrementing
            logger.warning(f"Invalid template_id format: {project_data.template_id}")
    
    new_project = Project(
        student_id=current_student.id,
        title=project_data.title,
        description=project_data.description,
        tech_stack=project_data.tech_stack,
        role=project_data.role,
        github_url=project_data.github_url,
        demo_url=project_data.demo_url,
        start_date=project_data.start_date,
        end_date=project_data.end_date,
        team_size=project_data.team_size,
        project_type=project_data.project_type
    )
    
    db.add(new_project)
    await db.commit()
    await db.refresh(new_project)
    
    # Log project addition for audit trail
    ip_address = request.client.host if request.client else "unknown"
    await analytics_service.log_profile_change(
        user_id=current_student.id,
        user_type="student",
        field_changed="project_title",
        old_value=None,
        new_value=project_data.title,
        ip_address=ip_address
    )
    
    # Trigger CRS recalculation
    await _trigger_profile_update_tasks(current_student.id)
    
    return ProjectResponse.model_validate(new_project)


@router.put("/me/projects/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: str,
    project_data: ProjectUpdate,
    request: Request,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
) -> ProjectResponse:
    """
    Update an existing project.
    """
    stmt = select(Project).where(
        Project.id == project_id,
        Project.student_id == current_student.id
    )
    result = await db.execute(stmt)
    project = result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Capture before state for audit logging
    update_dict = project_data.model_dump(exclude_unset=True)
    before_values = {
        field: getattr(project, field) 
        for field in update_dict.keys()
    }
    
    # Update with partial data
    for field, value in update_dict.items():
        setattr(project, field, value)
    
    project.updated_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(project)
    
    # Log project updates for audit trail (log primary fields only)
    ip_address = request.client.host if request.client else "unknown"
    for field in ["title", "description"]:
        if field in update_dict:
            await analytics_service.log_profile_change(
                user_id=current_student.id,
                user_type="student",
                field_changed=f"project_{field}",
                old_value=before_values.get(field),
                new_value=update_dict[field],
                ip_address=ip_address
            )
    
    # Trigger CRS recalculation
    await _trigger_profile_update_tasks(current_student.id)
    
    return ProjectResponse.model_validate(project)


@router.delete("/me/projects/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(
    project_id: str,
    request: Request,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a project from student profile.
    """
    stmt = select(Project).where(
        Project.id == project_id,
        Project.student_id == current_student.id
    )
    result = await db.execute(stmt)
    project = result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Capture before state for audit logging
    project_title = project.title
    
    await db.delete(project)
    await db.commit()
    
    # Log project deletion for audit trail
    ip_address = request.client.host if request.client else "unknown"
    await analytics_service.log_profile_change(
        user_id=current_student.id,
        user_type="student",
        field_changed="project_title",
        old_value=project_title,
        new_value=None,
        ip_address=ip_address
    )
    
    # Trigger CRS recalculation
    await _trigger_profile_update_tasks(current_student.id)


# Resume Management Endpoints
def extract_text_from_pdf(file_content: bytes) -> str:
    """Extract text from PDF file."""
    if not PyPDF2:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="PDF parsing not available"
        )
    
    try:
        pdf_file = io.BytesIO(file_content)
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text()
        return text
    except Exception as e:
        logger.error(f"Error extracting text from PDF: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to parse PDF file"
        )


def extract_text_from_docx(file_content: bytes) -> str:
    """Extract text from DOCX file."""
    if not docx:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="DOCX parsing not available"
        )
    
    try:
        docx_file = io.BytesIO(file_content)
        doc = docx.Document(docx_file)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text
    except Exception as e:
        logger.error(f"Error extracting text from DOCX: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to parse DOCX file"
        )


@router.post("/me/resume", response_model=ResumeUploadResponse)
async def upload_resume(
    request: Request,
    file: UploadFile = File(...),
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
) -> ResumeUploadResponse:
    """
    Upload resume and extract skills automatically.
    """
    # Read file content
    content = await file.read()
    
    # Comprehensive file validation using FileValidationService
    try:
        sanitized_filename, actual_mime_type = file_validation_service.validate_resume(
            content, file.filename, file.content_type
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    # Upload to S3 using sanitized filename and actual MIME type
    try:
        resume_url = await s3_service.upload_file(
            content,
            sanitized_filename,
            actual_mime_type,
            "resumes"
        )
    except Exception as e:
        logger.error(f"Error uploading to S3: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to upload resume"
        )
    
    # Extract text from file based on actual MIME type (not claimed type)
    try:
        if actual_mime_type == "application/pdf":
            text = extract_text_from_pdf(content)
        elif actual_mime_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
            text = extract_text_from_docx(content)
        else:
            text = ""
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error extracting text: {e}")
        text = ""
    
    # Enhanced parsing with BERT and scoring
    extracted_skills = []
    ats_score = None
    quality_score = None
    parsed_data_full = None
    recommendations = []
    
    if text:
        try:
            # Use enhanced parser for better skill extraction
            parsed_data_full = enhanced_parser.parse_resume_advanced(text)
            extracted_skills = parsed_data_full.get("skills", [])
            
            # Calculate ATS score
            try:
                ats_result = ats_scorer.calculate_ats_score(text, content, file.content_type)
                ats_score = ats_result['overall_score']
                recommendations.extend(ats_result['recommendations'][:3])
            except Exception as e:
                logger.error(f"ATS scoring failed: {e}")
            
            # Calculate quality score
            try:
                quality_result = quality_analyzer.calculate_quality_score(text, parsed_data_full)
                quality_score = quality_result['overall_score']
                recommendations.extend(quality_result['improvement_suggestions'][:2])
            except Exception as e:
                logger.error(f"Quality analysis failed: {e}")
            
            # Add extracted skills to student profile if they don't exist
            for skill_data in extracted_skills:
                # Normalize skill name: trim whitespace
                normalized_skill_name = skill_data["skill_name"].strip()
                
                # Check if skill already exists (case-insensitive)
                stmt = select(StudentSkill).where(
                    StudentSkill.student_id == current_student.id,
                    func.lower(StudentSkill.skill_name) == func.lower(normalized_skill_name)
                )
                result = await db.execute(stmt)
                existing_skill = result.scalar_one_or_none()
                
                if not existing_skill:
                    # Extract years of experience for this skill from resume text
                    years_of_experience = resume_parser.extract_experience_years(text, normalized_skill_name)
                    
                    # Map experience years to proficiency level (more nuanced than default 3)
                    if years_of_experience >= 5:
                        proficiency_level = 5  # Expert
                    elif years_of_experience >= 3:
                        proficiency_level = 4  # Advanced
                    elif years_of_experience >= 1:
                        proficiency_level = 3  # Intermediate
                    elif years_of_experience > 0:
                        proficiency_level = 2  # Beginner
                    else:
                        proficiency_level = 3  # Default to intermediate if no experience mentioned
                    
                    new_skill = StudentSkill(
                        student_id=current_student.id,
                        skill_name=normalized_skill_name,
                        proficiency_level=proficiency_level,
                        years_of_experience=years_of_experience if years_of_experience > 0 else None,
                        source="resume_parsed"
                    )
                    db.add(new_skill)
        except Exception as e:
            logger.error(f"Error parsing resume: {e}")
    
    # Update student record with sanitized filename
    current_student.resume_url = resume_url
    current_student.resume_filename = sanitized_filename
    current_student.resume_uploaded_at = datetime.utcnow()
    
    # Create a resume version record for tracking (single creation only)
    resume_version = ResumeVersion(
        student_id=current_student.id,
        version_name=f"Upload_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
        version_type="uploaded",
        resume_url=resume_url,
        resume_filename=sanitized_filename,
        file_format=actual_mime_type,
        is_primary=True,
        ats_score=ats_score,
        quality_score=quality_score,
        parsed_data=parsed_data_full,
    )
    db.add(resume_version)
    
    await db.commit()
    await db.refresh(resume_version)
    
    # Trigger CRS recalculation
    await _trigger_profile_update_tasks(current_student.id)
    
    message = f"Resume uploaded successfully. {len(extracted_skills)} skills extracted."
    if ats_score:
        message += f" ATS Score: {ats_score}/100."
    if quality_score:
        message += f" Quality Score: {quality_score}/100."
    
    # Format extracted skills for response
    formatted_skills = [
        {
            "skill_name": skill.get("skill_name", ""),
            "category": skill.get("category", "other"),
            "source": skill.get("source", "resume_parsed")
        }
        for skill in extracted_skills
    ]
    
    return ResumeUploadResponse(
        resume_url=resume_url,
        resume_filename=sanitized_filename,
        extracted_skills=formatted_skills,
        version_id=str(resume_version.id),
        ats_score=ats_score,
        quality_score=quality_score,
        recommendations=recommendations,
        message=message
    )


@router.get("/me/resume")
async def get_resume_url(
    current_student: Student = Depends(get_current_student)
) -> Dict[str, str]:
    """
    Get presigned URL for downloading resume.
    """
    if not current_student.resume_url:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No resume uploaded"
        )
    
    try:
        presigned_url = await s3_service.get_presigned_url(current_student.resume_url)
    except Exception as e:
        logger.error(f"Error generating presigned URL: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate download URL"
        )
    
    return {
        "resume_url": presigned_url,
        "filename": current_student.resume_filename
    }


@router.delete("/me/resume", status_code=status.HTTP_204_NO_CONTENT)
async def delete_resume(
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete the current student's resume from S3 and database.
    """
    if not current_student.resume_url:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No resume uploaded"
        )
    
    # Delete file from S3
    try:
        deleted = await s3_service.delete_file(current_student.resume_url)
        if not deleted:
            logger.warning(f"Failed to delete resume from S3: {current_student.resume_url}")
    except Exception as e:
        logger.error(f"Error deleting resume from S3: {e}")
        # Continue to update database even if S3 delete fails
    
    # Clear resume fields in database
    current_student.resume_url = None
    current_student.resume_filename = None
    current_student.resume_uploaded_at = None
    
    await db.commit()
    
    # Trigger CRS recalculation
    await _trigger_profile_update_tasks(current_student.id)


# ===========================
# Resume Intelligence Endpoints
# ===========================

@router.get("/me/resume/versions", response_model=list[ResumeVersionResponse])
async def get_resume_versions(
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
) -> list[ResumeVersionResponse]:
    """
    Get all resume versions for the current student with A/B testing metrics.
    """
    stmt = select(ResumeVersion).where(
        ResumeVersion.student_id == current_student.id
    ).order_by(ResumeVersion.created_at.desc())
    
    result = await db.execute(stmt)
    versions = result.scalars().all()
    
    return [
        ResumeVersionResponse(
            id=v.id,
            version_name=v.version_name,
            version_type=v.version_type,
            resume_url=v.resume_url,
            resume_filename=v.resume_filename,
            file_format=v.file_format,
            is_primary=v.is_primary,
            ats_score=v.ats_score,
            quality_score=v.quality_score,
            applications_count=v.applications_count,
            response_count=v.response_count,
            interview_count=v.interview_count,
            success_rate=v.success_rate,
            created_at=v.created_at,
            updated_at=v.updated_at,
        )
        for v in versions
    ]


@router.post("/me/resume/analyze", response_model=ResumeAnalysisResponse)
async def analyze_resume_version(
    request: Dict[str, str],
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
) -> ResumeAnalysisResponse:
    """
    Get comprehensive analysis (ATS + Quality) for a specific resume version.
    Uses caching for 24 hours to avoid repeated expensive analysis.
    
    Request body:
        version_id: Resume version ID to analyze
    """
    version_id = request.get("version_id")
    if not version_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="version_id is required"
        )
    # Get the resume version
    stmt = select(ResumeVersion).where(
        ResumeVersion.id == version_id,
        ResumeVersion.student_id == current_student.id
    )
    result = await db.execute(stmt)
    version = result.scalar_one_or_none()
    
    if not version:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume version not found"
        )
    
    # Check Redis cache first (24h TTL)
    cache_key = f"resume_analysis:{version_id}"
    try:
        cached_result = await redis_client.get(cache_key)
        if cached_result:
            logger.info(f"Returning cached analysis for version {version_id}")
            return ResumeAnalysisResponse(**cached_result)
    except Exception as e:
        logger.warning(f"Cache retrieval failed: {e}")
    
    # Download resume from S3
    try:
        file_content = await s3_service.download_file(version.resume_url)
    except Exception as e:
        logger.error(f"Error downloading resume from S3: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to download resume"
        )
    
    # Extract text
    try:
        if version.file_format == "application/pdf":
            text = extract_text_from_pdf(file_content)
        else:
            text = extract_text_from_docx(file_content)
    except Exception as e:
        logger.error(f"Error extracting text: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to parse resume file"
        )
    
    # Run comprehensive analysis
    try:
        # Parse resume
        parsed_data = enhanced_parser.parse_resume_advanced(text)
        
        # ATS scoring
        ats_result = ats_scorer.calculate_ats_score(text, file_content, version.file_format)
        
        # Quality analysis
        quality_result = quality_analyzer.calculate_quality_score(text, parsed_data)
        
        # Build response
        response = ResumeAnalysisResponse(
            version_id=version_id,
            ats_analysis=ATSScoreResponse(**ats_result),
            quality_analysis=quality_result,
            parsed_data=parsed_data,
            improvement_priority=_determine_improvement_priority(ats_result, quality_result),
        )
        
        # Cache for 24 hours (86400 seconds)
        try:
            await redis_client.set(cache_key, response.dict(), ttl=86400)
            logger.info(f"Cached analysis for version {version_id}")
        except Exception as e:
            logger.warning(f"Failed to cache analysis: {e}")
        
        return response
        
    except Exception as e:
        logger.error(f"Error analyzing resume: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to analyze resume"
        )


def _determine_improvement_priority(ats_result: dict, quality_result: dict) -> list[str]:
    """Helper to determine top 3 improvement priorities based on scores."""
    priorities = []
    
    # Check ATS components
    ats_breakdown = ats_result.get('breakdown', {})
    if ats_breakdown.get('format_score', 100) < 70:
        priorities.append("Improve document formatting for better ATS compatibility")
    if ats_breakdown.get('keyword_score', 100) < 70:
        priorities.append("Add more relevant keywords and industry terms")
    if ats_breakdown.get('structure_score', 100) < 70:
        priorities.append("Reorganize sections with standard headings")
    
    # Check quality components
    quality_breakdown = quality_result.get('breakdown', {})
    if quality_breakdown.get('content_quality', 100) < 70:
        priorities.append("Enhance content with stronger achievement statements")
    if quality_breakdown.get('action_verbs', 100) < 70:
        priorities.append("Use more impactful action verbs")
    if quality_breakdown.get('quantification', 100) < 70:
        priorities.append("Add quantifiable metrics and achievements")
    
    return priorities[:3]


@router.post("/me/resume/versions", response_model=ResumeUploadResponse)
async def upload_additional_resume_version(
    file: UploadFile = File(...),
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
) -> ResumeUploadResponse:
    """
    Upload an additional resume version (not primary).
    Performs parsing, ATS scoring, and quality analysis.
    """
    # Read file content
    content = await file.read()
    
    # Comprehensive file validation using FileValidationService
    try:
        sanitized_filename, actual_mime_type = file_validation_service.validate_resume(
            content, file.filename, file.content_type
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    # Upload to S3 using sanitized filename and actual MIME type
    try:
        resume_url = await s3_service.upload_file(
            content,
            sanitized_filename,
            actual_mime_type,
            "resumes"
        )
    except Exception as e:
        logger.error(f"Error uploading to S3: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to upload resume"
        )
    
    # Extract text from file based on actual MIME type (not claimed type)
    try:
        if actual_mime_type == "application/pdf":
            text = extract_text_from_pdf(content)
        elif actual_mime_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
            text = extract_text_from_docx(content)
        else:
            text = ""
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error extracting text: {e}")
        text = ""
    
    # Enhanced parsing with BERT and scoring
    extracted_skills = []
    ats_score = None
    quality_score = None
    parsed_data_full = None
    recommendations = []
    
    if text:
        try:
            # Use enhanced parser for better skill extraction
            parsed_data_full = enhanced_parser.parse_resume_advanced(text)
            extracted_skills = parsed_data_full.get("skills", [])
            
            # Calculate ATS score
            try:
                ats_result = ats_scorer.calculate_ats_score(text, content, actual_mime_type)
                ats_score = ats_result['overall_score']
                recommendations.extend(ats_result['recommendations'][:3])
            except Exception as e:
                logger.error(f"ATS scoring failed: {e}")
            
            # Calculate quality score
            try:
                quality_result = quality_analyzer.calculate_quality_score(text, parsed_data_full)
                quality_score = quality_result['overall_score']
                recommendations.extend(quality_result['improvement_suggestions'][:2])
            except Exception as e:
                logger.error(f"Quality analysis failed: {e}")
        except Exception as e:
            logger.error(f"Error parsing resume: {e}")
    
    # Create resume version (non-primary)
    version_name = f"Upload_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
    resume_version = ResumeVersion(
        student_id=current_student.id,
        version_name=version_name,
        version_type="uploaded",
        resume_url=resume_url,
        resume_filename=sanitized_filename,
        file_format=actual_mime_type,
        is_primary=False,  # Not primary by default
        ats_score=ats_score,
        quality_score=quality_score,
        parsed_data=parsed_data_full,
    )
    db.add(resume_version)
    
    await db.commit()
    await db.refresh(resume_version)
    
    message = f"Additional resume version uploaded successfully. {len(extracted_skills)} skills extracted."
    if ats_score:
        message += f" ATS Score: {ats_score}/100."
    if quality_score:
        message += f" Quality Score: {quality_score}/100."
    
    # Format extracted skills for response
    formatted_skills = [
        {
            "skill_name": skill.get("skill_name", ""),
            "category": skill.get("category", "other"),
            "source": skill.get("source", "resume_parsed")
        }
        for skill in extracted_skills
    ]
    
    return ResumeUploadResponse(
        resume_url=resume_url,
        resume_filename=sanitized_filename,
        extracted_skills=formatted_skills,
        version_id=str(resume_version.id),
        ats_score=ats_score,
        quality_score=quality_score,
        recommendations=recommendations,
        message=message
    )


@router.post("/me/resume/build", response_model=ResumeBuilderResponse)
async def build_resume(
    request: ResumeBuilderRequest,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
) -> ResumeBuilderResponse:
    """
    Generate an ATS-optimized resume from student profile using templates.
    """
    # Validate template
    available_templates = resume_builder.get_available_templates()
    template_ids = [t['id'] for t in available_templates]
    if request.template_name not in template_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid template. Available: {', '.join(template_ids)}"
        )
    
    # Generate resume using the new Student-based API
    try:
        # Fetch related data with selectin loading
        await db.refresh(current_student, ['skills', 'certifications', 'projects', 'college', 'career_interests', 'crs_history'])
        
        # Prepare customizations if custom summary is provided
        customizations = {}
        if request.custom_summary:
            customizations['summary'] = request.custom_summary
            customizations['auto_generate_summary'] = False
        else:
            customizations['auto_generate_summary'] = True
        
        # Generate resume using the async Student-based API
        pdf_bytes = await resume_builder.build_resume(
            student=current_student,
            template_name=request.template_name,
            customizations=customizations if customizations else None
        )
        
    except Exception as e:
        logger.error(f"Error building resume: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate resume: {str(e)}"
        )
    
    # Upload to S3
    try:
        filename = f"{request.version_name.replace(' ', '_')}_{datetime.utcnow().strftime('%Y%m%d')}.pdf"
        resume_url = await s3_service.upload_file(
            pdf_bytes,
            filename,
            "application/pdf",
            "resumes"
        )
    except Exception as e:
        logger.error(f"Error uploading generated resume: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to upload generated resume"
        )
    
    # Create resume version
    resume_version = ResumeVersion(
        student_id=current_student.id,
        version_name=request.version_name,
        version_type=request.version_type or "generated",
        resume_url=resume_url,
        resume_filename=filename,
        file_format="application/pdf",
        is_primary=False,  # User must manually set as primary
    )
    db.add(resume_version)
    await db.commit()
    await db.refresh(resume_version)
    
    return ResumeBuilderResponse(
        version_id=resume_version.id,
        resume_url=resume_url,
        resume_filename=filename,
        pdf_preview=None,  # Frontend will fetch via presigned URL
        message=f"Resume generated successfully using {request.template_name} template"
    )


@router.put("/me/resume/versions/{version_id}/primary", response_model=ResumeVersionResponse)
async def set_primary_resume(
    version_id: str,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
) -> ResumeVersionResponse:
    """
    Set a specific resume version as the primary one.
    Only one version can be primary at a time.
    """
    # Verify version exists and belongs to student
    stmt = select(ResumeVersion).where(
        ResumeVersion.id == version_id,
        ResumeVersion.student_id == current_student.id
    )
    result = await db.execute(stmt)
    version = result.scalar_one_or_none()
    
    if not version:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume version not found"
        )
    
    # Unset all other versions as non-primary
    stmt = select(ResumeVersion).where(
        ResumeVersion.student_id == current_student.id,
        ResumeVersion.is_primary == True
    )
    result = await db.execute(stmt)
    current_primary = result.scalars().all()
    
    for v in current_primary:
        v.is_primary = False
    
    # Set this version as primary
    version.is_primary = True
    
    # Update student's main resume fields
    current_student.resume_url = version.resume_url
    current_student.resume_filename = version.resume_filename
    
    await db.commit()
    await db.refresh(version)
    
    return ResumeVersionResponse(
        id=version.id,
        version_name=version.version_name,
        version_type=version.version_type,
        resume_url=version.resume_url,
        resume_filename=version.resume_filename,
        file_format=version.file_format,
        is_primary=version.is_primary,
        ats_score=version.ats_score,
        quality_score=version.quality_score,
        applications_count=version.applications_count,
        response_count=version.response_count,
        interview_count=version.interview_count,
        success_rate=version.success_rate,
        created_at=version.created_at,
        updated_at=version.updated_at,
    )


@router.delete("/me/resume/versions/{version_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_resume_version(
    version_id: str,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a specific resume version.
    Cannot delete the primary version if it's the only one.
    """
    # Get the version
    stmt = select(ResumeVersion).where(
        ResumeVersion.id == version_id,
        ResumeVersion.student_id == current_student.id
    )
    result = await db.execute(stmt)
    version = result.scalar_one_or_none()
    
    if not version:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume version not found"
        )
    
    # Check if it's the primary and only version
    if version.is_primary:
        stmt = select(func.count(ResumeVersion.id)).where(
            ResumeVersion.student_id == current_student.id
        )
        result = await db.execute(stmt)
        total_versions = result.scalar()
        
        if total_versions == 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete the only resume version. Upload a new one first."
            )
    
    # Delete from S3
    try:
        await s3_service.delete_file(version.resume_url)
    except Exception as e:
        logger.error(f"Error deleting from S3: {e}")
        # Continue with database deletion
    
    # Invalidate analysis cache
    try:
        await redis_client.delete(f"resume_analysis:{version_id}")
        logger.info(f"Invalidated cache for deleted version {version_id}")
    except Exception as e:
        logger.warning(f"Failed to invalidate cache: {e}")
    
    # Delete from database
    await db.delete(version)
    await db.commit()


@router.get("/me/resume/ab-testing", response_model=ResumeABTestingResponse)
async def get_ab_testing_results(
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
) -> ResumeABTestingResponse:
    """
    Get A/B testing results comparing performance of different resume versions.
    """
    # Get all versions with their metrics
    stmt = select(ResumeVersion).where(
        ResumeVersion.student_id == current_student.id
    ).order_by(ResumeVersion.success_rate.desc().nullslast())
    
    result = await db.execute(stmt)
    versions = result.scalars().all()
    
    if not versions:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No resume versions found"
        )
    
    # Calculate aggregate metrics
    total_applications = sum(v.applications_count for v in versions)
    total_responses = sum(v.response_count for v in versions)
    total_interviews = sum(v.interview_count for v in versions)
    
    overall_response_rate = (total_responses / total_applications * 100) if total_applications > 0 else 0
    overall_interview_rate = (total_interviews / total_applications * 100) if total_applications > 0 else 0
    
    # Find best performing version
    best_version = versions[0] if versions else None
    
    return ResumeABTestingResponse(
        total_versions=len(versions),
        total_applications=total_applications,
        overall_response_rate=round(overall_response_rate, 2),
        overall_interview_rate=round(overall_interview_rate, 2),
        best_performing_version=best_version.version_name if best_version else None,
        versions=[
            {
                'version_id': v.id,
                'version_name': v.version_name,
                'version_type': v.version_type,
                'applications_count': v.applications_count,
                'response_count': v.response_count,
                'interview_count': v.interview_count,
                'success_rate': v.success_rate or 0,
                'ats_score': v.ats_score,
                'quality_score': v.quality_score,
                'is_primary': v.is_primary,
            }
            for v in versions
        ],
        insights=_generate_ab_insights(versions),
    )


def _generate_ab_insights(versions: list[ResumeVersion]) -> list[str]:
    """Generate actionable insights from A/B testing data."""
    insights = []
    
    if not versions or len(versions) < 2:
        insights.append("Upload multiple resume versions to compare performance")
        return insights
    
    # Find best and worst performers
    versions_with_apps = [v for v in versions if v.applications_count > 0]
    if versions_with_apps:
        best = max(versions_with_apps, key=lambda v: v.success_rate or 0)
        worst = min(versions_with_apps, key=lambda v: v.success_rate or 0)
        
        if best.success_rate and worst.success_rate and best.id != worst.id:
            diff = best.success_rate - worst.success_rate
            insights.append(
                f"'{best.version_name}' performs {diff:.1f}% better than '{worst.version_name}'"
            )
        
        # ATS score correlation
        high_ats_versions = [v for v in versions_with_apps if v.ats_score and v.ats_score >= 80]
        if high_ats_versions:
            avg_success = sum(v.success_rate or 0 for v in high_ats_versions) / len(high_ats_versions)
            if avg_success > 20:
                insights.append(
                    f"Resumes with ATS score ≥80 have {avg_success:.1f}% average success rate"
                )
        
        # Version type insights
        generated_versions = [v for v in versions_with_apps if v.version_type == "generated"]
        uploaded_versions = [v for v in versions_with_apps if v.version_type == "uploaded"]
        
        if generated_versions and uploaded_versions:
            gen_avg = sum(v.success_rate or 0 for v in generated_versions) / len(generated_versions)
            up_avg = sum(v.success_rate or 0 for v in uploaded_versions) / len(uploaded_versions)
            better = "Generated" if gen_avg > up_avg else "Uploaded"
            insights.append(f"{better} resumes are performing better on average")
    
    if len(insights) == 0:
        insights.append("Apply to more jobs to gather meaningful A/B testing data")
    
    return insights


@router.get("/me/resume/templates")
async def get_available_templates() -> Dict[str, list[str]]:
    """
    Get list of available resume templates for the builder.
    """
    templates = resume_builder.get_available_templates()
    return {
        "templates": templates,
        "descriptions": {
            "modern": "Clean, single-column layout with ATS optimization",
            "classic": "Traditional format with professional serif fonts",
            "minimal": "Ultra-clean design with emphasis on content",
        }
    }


@router.post("/me/github/sync", response_model=GitHubSyncResponse)
async def sync_github_projects(
    request: GitHubSyncRequest = None,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
):
    """
    Sync GitHub repositories to student profile.
    Auto-imports public repositories with stats (commits, stars, languages).
    If github_url is provided in request, syncs only that repo; otherwise syncs all repos.
    """
    try:
        # Check if syncing a single repo or all repos
        if request and request.github_url:
            # Validate the provided GitHub URL
            if not github_service.validate_github_url(request.github_url):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid GitHub repository URL format"
                )
            
            # Sync single repository
            sync_results = await github_service.sync_single_repository(
                student=current_student,
                repo_url=request.github_url,
                db=db
            )
        else:
            # Check if student has github_url for syncing all repos
            if not current_student.github_url:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="GitHub URL not set in profile. Please update your profile with your GitHub URL."
                )
            
            # Sync all GitHub projects
            sync_results = await github_service.sync_student_github_projects(
                student=current_student,
                db=db
            )
        
        # Invalidate project-related caches
        await redis_client.delete_pattern(f"projects:*:{current_student.id}:*")
        
        # Trigger CRS recalculation (project count affects CRS)
        calculate_crs_task.delay(current_student.id)
        
        # Build success message
        message = f"Successfully synced {sync_results['projects_synced']} projects from GitHub. "
        if sync_results['projects_created'] > 0:
            message += f"Created {sync_results['projects_created']} new projects. "
        if sync_results['projects_updated'] > 0:
            message += f"Updated {sync_results['projects_updated']} existing projects."
        
        logger.info(f"GitHub sync completed for student {current_student.id}: {sync_results}")
        
        return GitHubSyncResponse(
            projects_synced=sync_results['projects_synced'],
            projects_created=sync_results['projects_created'],
            projects_updated=sync_results['projects_updated'],
            errors=sync_results.get('errors', []),
            message=message
        )
        
    except HTTPException:
        raise
    except ValueError as e:
        # Handle GitHub API errors (rate limits, authentication, etc.)
        logger.error(f"GitHub sync error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error during GitHub sync: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to sync GitHub projects: {str(e)}"
        )

