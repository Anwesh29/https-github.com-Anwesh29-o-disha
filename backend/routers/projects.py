"""
Projects Router - Project suggestion, templates, and collaboration endpoints.
Follows the pattern from recommendations.py with Redis caching and dependency injection.
"""

import logging
import uuid
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, exists
from sqlalchemy.exc import IntegrityError

from database import get_db
from core.deps import get_current_student
from models.student import Student
from models.project import Project
from models.project_template import ProjectTemplate
from models.project_collaboration import ProjectCollaboration
from models.career_path import CareerPath
from schemas.project import (
    ProjectSuggestionRequest,
    ProjectSuggestionsResponse,
    ProjectSuggestion,
    ProjectTemplateResponse,
    CollaborationMatchRequest,
    CollaborationMatchResponse,
    CollaborationMatch,
    CollaborationRequestCreate,
    CollaborationRequestResponse,
    CollaborationStatusUpdate,
)
from services.project_suggestion_service import ProjectSuggestionService
from services.collaboration_matching_service import CollaborationMatchingService
from services.skill_gap_analyzer import SkillGapAnalyzer
from services.redis_client import RedisClient
from services.email_notification_service import EmailNotificationService
from services.recommendation_service import RecommendationService

logger = logging.getLogger(__name__)

# Initialize router
router = APIRouter(prefix="/api/projects", tags=["Project Ideas & Collaboration"])

# Initialize services
project_suggestion_service = ProjectSuggestionService()
collaboration_service = CollaborationMatchingService()
skill_gap_analyzer = SkillGapAnalyzer()
redis_client = RedisClient()
email_service = EmailNotificationService()


def get_recommendation_service(request: Request) -> RecommendationService:
    """Dependency to get the preloaded recommendation service from app state"""
    if not hasattr(request.app.state, 'recommendation_service'):
        logger.warning("Recommendation service not available in app state")
        return None
    return request.app.state.recommendation_service


@router.post("/suggestions", response_model=ProjectSuggestionsResponse)
async def get_project_suggestions(
    request: ProjectSuggestionRequest,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
    recommendation_service: Optional[RecommendationService] = Depends(get_recommendation_service)
):
    """
    Get personalized project suggestions based on skill gaps and career goals.
    Results are cached for 24 hours.
    """
    try:
        # Build cache key
        cache_key = f"projects:suggestions:{current_student.id}:{request.target_role}:{request.domain}:{request.difficulty}"
        
        # Check Redis cache
        cached_result = await redis_client.get(cache_key)
        if cached_result:
            logger.info(f"Returning cached project suggestions for student {current_student.id}")
            # Reconstruct Pydantic model from cached dict
            return ProjectSuggestionsResponse(**cached_result)
        
        # Determine skill gaps
        skill_gaps = []
        target_role = request.target_role
        
        if request.skill_gaps:
            # Use provided skill gaps
            skill_gaps = request.skill_gaps
        else:
            # Auto-detect skill gaps from career path or target role
            
            # Fallback: If no target_role provided and no skill_gaps, fetch top career recommendation
            if not target_role and recommendation_service:
                # Get student's top career recommendation
                career_paths_query = select(CareerPath).where(CareerPath.is_active == True)
                career_paths_result = await db.execute(career_paths_query)
                career_paths = career_paths_result.scalars().all()
                
                if career_paths:
                    recommendations = await recommendation_service.get_recommendations(
                        current_student,
                        career_paths,
                        top_k=1
                    )
                    
                    if recommendations:
                        top_recommendation = recommendations[0]
                        target_role = top_recommendation['name']
                        logger.info(f"Using top career recommendation as fallback: {target_role}")
            
            if target_role:
                # Query career path for target role
                query = select(CareerPath).where(
                    CareerPath.title.ilike(f"%{target_role}%")
                ).limit(1)
                result = await db.execute(query)
                career_path = result.scalar_one_or_none()
                
                if career_path:
                    # Analyze gaps
                    gap_analysis = skill_gap_analyzer.analyze_gaps(
                        current_student,
                        career_path
                    )
                    skill_gaps = [gap['skill_name'] for gap in gap_analysis['skill_gaps']]
        
        # Get project suggestions
        suggestions = await project_suggestion_service.suggest_projects(
            student=current_student,
            target_role=target_role or "General",
            skill_gaps=skill_gaps,
            db=db,
            count=request.count,
            domain=request.domain,
            difficulty=request.difficulty
        )
        
        # Build response
        response = ProjectSuggestionsResponse(
            suggestions=[ProjectSuggestion(**s) for s in suggestions],
            total_templates_analyzed=len(suggestions),
            skill_gaps_identified=skill_gaps,
            generated_at=datetime.utcnow().isoformat()
        )
        
        # Cache for 24 hours
        await redis_client.set(cache_key, response.model_dump(), ex=86400)
        
        logger.info(f"Generated {len(suggestions)} project suggestions for student {current_student.id}")
        return response
        
    except Exception as e:
        logger.error(f"Error generating project suggestions: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate project suggestions: {str(e)}"
        )


@router.get("/templates", response_model=List[ProjectTemplateResponse])
async def get_project_templates(
    domain: Optional[str] = None,
    difficulty: Optional[str] = None,
    skills: Optional[List[str]] = None,
    limit: int = 20,
    offset: int = 0,
    db: AsyncSession = Depends(get_db)
):
    """
    Browse project template catalog with filters.
    Results are cached for 7 days.
    """
    try:
        # Build cache key (include skills in cache key)
        skills_key = ",".join(sorted(skills)) if skills else "none"
        cache_key = f"projects:templates:{domain}:{difficulty}:{skills_key}:{limit}:{offset}"
        
        # Check cache
        cached_result = await redis_client.get(cache_key)
        if cached_result:
            # Reconstruct Pydantic models from cached list of dicts
            return [ProjectTemplateResponse(**item) for item in cached_result]
        
        # Build query
        query = select(ProjectTemplate).where(ProjectTemplate.is_active == True)
        
        # Apply filters
        if domain and domain != 'all':
            query = query.where(ProjectTemplate.domain == domain)
        
        if difficulty and difficulty != 'all':
            query = query.where(ProjectTemplate.difficulty == difficulty)
        
        # Filter by skills if provided (SQL-level filtering before pagination using JSONB overlap)
        if skills:
            # Convert skills to lowercase for case-insensitive matching
            skills_lower = [skill.lower() for skill in skills]
            
            # Create aliases for the JSONB array elements
            # jsonb_array_elements_text returns a single-column result set with a column named 'value'
            # We reference it using alias.c.value to properly access the SRF result column
            elem_req = func.jsonb_array_elements_text(ProjectTemplate.skills_required).alias('elem_req')
            elem_learn = func.jsonb_array_elements_text(ProjectTemplate.skills_learned).alias('elem_learn')
            
            # Create subqueries for skills_required and skills_learned
            # Reference the SRF column using alias.c.value for proper PostgreSQL correlation
            skills_required_match = exists(
                select(1).select_from(elem_req).where(
                    func.lower(elem_req.c.value).in_(skills_lower)
                )
            )
            
            skills_learned_match = exists(
                select(1).select_from(elem_learn).where(
                    func.lower(elem_learn.c.value).in_(skills_lower)
                )
            )
            
            # Apply OR condition: match in either skills_required or skills_learned
            query = query.where(or_(skills_required_match, skills_learned_match))
        
        # Order by usage count (popular first)
        query = query.order_by(ProjectTemplate.usage_count.desc())
        
        # Paginate AFTER filtering
        query = query.offset(offset).limit(limit)
        
        # Execute query
        result = await db.execute(query)
        templates = result.scalars().all()
        
        # Build response
        response = [
            ProjectTemplateResponse(
                id=str(t.id),
                title=t.title,
                description=t.description,
                domain=t.domain,
                difficulty=t.difficulty,
                skills_required=t.skills_required,
                skills_learned=t.skills_learned,
                estimated_hours=t.estimated_hours,
                learning_outcomes=t.learning_outcomes,
                example_features=t.example_features,
                tech_stack=t.tech_stack,
                prerequisites=t.prerequisites,
                difficulty_level=t.difficulty_level,
                resource_links=t.resource_links,
                github_examples=t.github_examples,
                is_active=t.is_active,
                usage_count=t.usage_count,
                avg_completion_rate=t.avg_completion_rate,
                created_at=t.created_at.isoformat(),
                updated_at=t.updated_at.isoformat()
            )
            for t in templates
        ]
        
        # Cache for 7 days
        await redis_client.set(cache_key, [r.model_dump() for r in response], ex=604800)
        
        return response
        
    except Exception as e:
        logger.error(f"Error fetching project templates: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch project templates: {str(e)}"
        )


@router.get("/templates/{template_id}", response_model=ProjectTemplateResponse)
async def get_project_template(
    template_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get single project template details."""
    try:
        # Parse template_id to UUID
        try:
            template_uuid = uuid.UUID(template_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid template ID format"
            )
        
        query = select(ProjectTemplate).where(ProjectTemplate.id == template_uuid)
        result = await db.execute(query)
        template = result.scalar_one_or_none()
        
        if not template:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project template not found"
            )
        
        return ProjectTemplateResponse(
            id=str(template.id),
            title=template.title,
            description=template.description,
            domain=template.domain,
            difficulty=template.difficulty,
            skills_required=template.skills_required,
            skills_learned=template.skills_learned,
            estimated_hours=template.estimated_hours,
            learning_outcomes=template.learning_outcomes,
            example_features=template.example_features,
            tech_stack=template.tech_stack,
            prerequisites=template.prerequisites,
            difficulty_level=template.difficulty_level,
            resource_links=template.resource_links,
            github_examples=template.github_examples,
            is_active=template.is_active,
            usage_count=template.usage_count,
            avg_completion_rate=template.avg_completion_rate,
            created_at=template.created_at.isoformat(),
            updated_at=template.updated_at.isoformat()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching template {template_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch template: {str(e)}"
        )


@router.post("/collaborate", response_model=CollaborationMatchResponse)
async def find_collaboration_partners(
    request: CollaborationMatchRequest,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
):
    """
    Find collaboration partners for a project.
    Results are cached for 1 hour.
    """
    try:
        # Get project
        query = select(Project).where(Project.id == request.project_id)
        result = await db.execute(query)
        project = result.scalar_one_or_none()
        
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        
        # Verify ownership or collaboration enabled
        if project.student_id != current_student.id and not project.collaboration_enabled:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Project collaboration is not enabled"
            )
        
        # Build cache key
        cache_key = f"projects:collaboration:{request.project_id}:{request.collaboration_type}:{request.top_k}"
        
        # Check cache
        cached_result = await redis_client.get(cache_key)
        if cached_result:
            # Reconstruct Pydantic model from cached dict
            return CollaborationMatchResponse(**cached_result)
        
        # Find partners based on collaboration type
        if request.collaboration_type == 'code_review':
            matches = await collaboration_service.find_code_review_partners(
                student=current_student,
                project_tech_stack=project.tech_stack or [],
                db=db,
                top_k=request.top_k
            )
        else:
            matches = await collaboration_service.find_collaboration_partners(
                student=current_student,
                project=project,
                db=db,
                top_k=request.top_k
            )
        
        # Build response
        response = CollaborationMatchResponse(
            matches=[CollaborationMatch(**m) for m in matches],
            project_title=project.title,
            tech_stack=project.tech_stack or [],
            generated_at=datetime.utcnow().isoformat()
        )
        
        # Cache for 1 hour
        await redis_client.set(cache_key, response.model_dump(), ex=3600)
        
        logger.info(f"Found {len(matches)} collaboration matches for project {request.project_id}")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error finding collaboration partners: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to find collaboration partners: {str(e)}"
        )


@router.post("/{project_id}/collaboration-request", response_model=CollaborationRequestResponse)
async def send_collaboration_request(
    project_id: str,
    request: CollaborationRequestCreate,
    background_tasks: BackgroundTasks,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
):
    """Send collaboration request to another student."""
    try:
        # Verify project ownership
        query = select(Project).where(Project.id == project_id)
        result = await db.execute(query)
        project = result.scalar_one_or_none()
        
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        
        if project.student_id != current_student.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't own this project"
            )
        
        # Prevent self-collaboration requests
        if request.target_student_id == current_student.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot send collaboration request to yourself"
            )
        
        # Verify target student exists
        target_student_query = select(Student).where(Student.id == request.target_student_id)
        target_student_result = await db.execute(target_student_query)
        target_student = target_student_result.scalar_one_or_none()
        
        if not target_student:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Target student not found"
            )
        
        # Check for existing pending/active requests to prevent duplicates
        existing_query = select(ProjectCollaboration).where(
            and_(
                ProjectCollaboration.project_id == project_id,
                ProjectCollaboration.student_id == request.target_student_id,
                ProjectCollaboration.status.in_(['pending', 'accepted', 'active'])
            )
        )
        existing_result = await db.execute(existing_query)
        existing_collaboration = existing_result.scalar_one_or_none()
        
        if existing_collaboration:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"A {existing_collaboration.status} collaboration request already exists for this student"
            )
        
        # Create collaboration request
        collaboration = ProjectCollaboration(
            project_id=project_id,
            student_id=request.target_student_id,
            collaboration_type=request.collaboration_type,
            status='pending',
            message=request.message
        )
        
        db.add(collaboration)
        
        try:
            await db.commit()
            await db.refresh(collaboration)
        except IntegrityError:
            await db.rollback()
            # Database unique constraint violation - duplicate request
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Collaboration request already exists"
            )
        
        # Send notification (background task)
        # background_tasks.add_task(
        #     email_service.send_collaboration_request_notification,
        #     target_student_id=request.target_student_id,
        #     project_title=project.title,
        #     sender_name=f"{current_student.first_name} {current_student.last_name}"
        # )
        
        logger.info(f"Collaboration request sent: {collaboration.id}")
        
        return CollaborationRequestResponse(
            id=str(collaboration.id),
            project_id=str(collaboration.project_id),
            student_id=str(collaboration.student_id),
            collaboration_type=collaboration.collaboration_type,
            status=collaboration.status,
            message=collaboration.message,
            created_at=collaboration.created_at.isoformat(),
            updated_at=collaboration.updated_at.isoformat(),
            project_title=project.title,
            student_name=None
        )
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Error sending collaboration request: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to send collaboration request: {str(e)}"
        )


@router.get("/collaboration-requests", response_model=List[CollaborationRequestResponse])
async def get_collaboration_requests(
    status_filter: Optional[str] = None,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
):
    """Get collaboration requests for current student (sent and received)."""
    try:
        # Build query for both received (where student_id matches) and sent (where project owner matches)
        # Received: requests where this student is the target (student_id == current_student.id)
        # Sent: requests where this student owns the project
        
        # Query for received and sent requests
        query = select(ProjectCollaboration).join(
            Project, ProjectCollaboration.project_id == Project.id
        ).where(
            or_(
                ProjectCollaboration.student_id == current_student.id,  # Received
                Project.student_id == current_student.id  # Sent
            )
        )
        
        if status_filter and status_filter != 'all':
            query = query.where(ProjectCollaboration.status == status_filter)
        
        query = query.order_by(ProjectCollaboration.created_at.desc())
        
        result = await db.execute(query)
        collaborations = result.scalars().all()
        
        # Build response with student names
        response = []
        for collab in collaborations:
            # Determine the "other party" for student_name
            # If this is a received request, show the sender (project owner)
            # If this is a sent request, show the recipient
            student_name = None
            if collab.student_id == current_student.id:
                # Received request - show project owner's name
                if collab.project and collab.project.student:
                    student_name = f"{collab.project.student.first_name} {collab.project.student.last_name}"
            else:
                # Sent request - show recipient's name
                if collab.student:
                    student_name = f"{collab.student.first_name} {collab.student.last_name}"
            
            response.append(CollaborationRequestResponse(
                id=str(collab.id),
                project_id=str(collab.project_id),
                student_id=str(collab.student_id),
                collaboration_type=collab.collaboration_type,
                status=collab.status,
                message=collab.message,
                created_at=collab.created_at.isoformat(),
                updated_at=collab.updated_at.isoformat(),
                project_title=collab.project.title if collab.project else None,
                student_name=student_name
            ))
        
        return response
        
    except Exception as e:
        logger.error(f"Error fetching collaboration requests: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch collaboration requests: {str(e)}"
        )


@router.put("/collaboration-requests/{request_id}/status", response_model=CollaborationRequestResponse)
async def update_collaboration_request_status(
    request_id: str,
    status_update: CollaborationStatusUpdate,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
):
    """Accept or decline collaboration request."""
    try:
        # Validate status value
        allowed_statuses = ['accepted', 'declined']
        if status_update.status not in allowed_statuses:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status. Must be one of: {', '.join(allowed_statuses)}"
            )
        
        # Get collaboration request
        query = select(ProjectCollaboration).where(ProjectCollaboration.id == request_id)
        result = await db.execute(query)
        collaboration = result.scalar_one_or_none()
        
        if not collaboration:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Collaboration request not found"
            )
        
        # Verify this student is the target
        if collaboration.student_id != current_student.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not the recipient of this request"
            )
        
        # Update status
        collaboration.status = status_update.status
        
        # If accepted and type is team_member, add to project team_members
        if status_update.status == 'accepted' and collaboration.collaboration_type == 'team_member':
            project = collaboration.project
            if project:
                team_members = project.team_members or []
                team_members.append({
                    'student_id': str(current_student.id),
                    'role': 'Collaborator'
                })
                project.team_members = team_members
                project.collaboration_status = 'team_formed'
        
        await db.commit()
        await db.refresh(collaboration)
        
        logger.info(f"Collaboration request {request_id} updated to {status_update.status}")
        
        return CollaborationRequestResponse(
            id=str(collaboration.id),
            project_id=str(collaboration.project_id),
            student_id=str(collaboration.student_id),
            collaboration_type=collaboration.collaboration_type,
            status=collaboration.status,
            message=collaboration.message,
            created_at=collaboration.created_at.isoformat(),
            updated_at=collaboration.updated_at.isoformat(),
            project_title=collaboration.project.title if collaboration.project else None,
            student_name=None
        )
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Error updating collaboration request: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update collaboration request: {str(e)}"
        )


@router.get("/{project_id}/similar")
async def get_similar_projects(
    project_id: str,
    top_k: int = 10,
    db: AsyncSession = Depends(get_db)
):
    """Find students building similar projects."""
    try:
        # Get project
        query = select(Project).where(Project.id == project_id)
        result = await db.execute(query)
        project = result.scalar_one_or_none()
        
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        
        # Find similar projects
        similar_projects = await collaboration_service.find_similar_projects(
            project=project,
            db=db,
            top_k=top_k
        )
        
        return {
            'similar_projects': similar_projects,
            'project_title': project.title,
            'tech_stack': project.tech_stack or []
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error finding similar projects: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to find similar projects: {str(e)}"
        )

