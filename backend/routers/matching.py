"""
Job-Student Matching Router

Provides bidirectional matching endpoints:
1. Student view: Find best matching jobs
2. Employer view: Find best matching candidates
3. Explainability: Understand match scores
"""

import logging
from typing import Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
from sqlalchemy.orm import selectinload

from database import get_db
from models.student import Student
from models.job import Job
from models.application import Application
from models.employer import Employer
from models.student_skill import StudentSkill
from schemas.matching import (
    StudentJobMatchRequest,
    StudentJobMatchResponse,
    JobMatchResult,
    JobCandidatesRequest,
    JobCandidatesResponse,
    CandidateMatchResult,
    ExplainMatchRequest,
    ExplainMatchResponse,
    MatchExplanation,
    MatchComponentBreakdown,
)
from core.deps import get_current_student, get_current_employer, get_current_principal
from services.matching_service import MatchingService
from services.redis_client import RedisClient

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/matching", tags=["Job-Student Matching"])

# Initialize services
matching_service = MatchingService()
redis_client = RedisClient()


@router.post("/student-jobs", response_model=StudentJobMatchResponse)
async def get_student_job_matches(
    request: StudentJobMatchRequest,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db)
):
    """
    Get top matching jobs for the authenticated student
    
    Uses hybrid matching algorithm to rank jobs by fit score.
    Results are cached for 1 hour.
    """
    try:
        # Check cache first
        cache_key = f"matches:student:{current_student.id}:jobs:{request.top_k}"
        if request.job_id:
            cache_key = f"matches:student:{current_student.id}:job:{request.job_id}"
        
        cached_result = await redis_client.get(cache_key)
        if cached_result:
            logger.info(f"Returning cached job matches for student {current_student.id}")
            cached_result["cached"] = True
            return StudentJobMatchResponse(**cached_result)
        
        # Build query for active jobs
        query = select(Job).where(Job.status == 'active').options(
            selectinload(Job.skills),
            selectinload(Job.employer)
        )
        
        # If specific job requested, filter to that job
        if request.job_id:
            query = query.where(Job.id == request.job_id)
        
        result = await db.execute(query)
        jobs = result.scalars().all()
        
        if not jobs:
            return StudentJobMatchResponse(
                matches=[],
                total_jobs_analyzed=0,
                generated_at=datetime.utcnow().isoformat(),
                cached=False
            )
        
        # Load student with relationships
        student_query = select(Student).where(Student.id == current_student.id).options(
            selectinload(Student.skills),
            selectinload(Student.certifications),
            selectinload(Student.projects),
            selectinload(Student.college),
            selectinload(Student.crs_history)
        )
        student_result = await db.execute(student_query)
        student = student_result.scalar_one()
        
        # Calculate match scores for all jobs
        match_results = []
        for job in jobs:
            try:
                match_score, explanation_dict = matching_service.calculate_match_score(student, job)
                
                # Build explanation object
                components = []
                for comp_key, comp_data in explanation_dict.items():
                    components.append(MatchComponentBreakdown(
                        component_name=comp_key.replace('_', ' ').title(),
                        score=comp_data["score"],
                        max_score=comp_data["max_score"],
                        percentage=comp_data["percentage"],
                        details=comp_data["details"]
                    ))
                
                # Generate human-readable explanation
                readable_explanation = matching_service.generate_explanation(match_score, explanation_dict)
                
                explanation = MatchExplanation(
                    overall_match_level=readable_explanation["overall_match_level"],
                    match_score=match_score,
                    components=components,
                    strengths=readable_explanation["strengths"],
                    areas_for_improvement=readable_explanation["areas_for_improvement"],
                    recommendation=readable_explanation["recommendation"]
                )
                
                job_match = JobMatchResult(
                    job_id=job.id,
                    job_title=job.title,
                    company_name=job.employer.company_name if job.employer else "Unknown",
                    match_score=match_score,
                    rank=0,  # Will be set after sorting
                    explanation=explanation,
                    job_details={
                        "location": job.location,
                        "job_type": job.job_type,
                        "salary_min": job.salary_min,
                        "salary_max": job.salary_max,
                        "posted_at": job.created_at.isoformat() if job.created_at else None
                    }
                )
                match_results.append(job_match)
                
            except Exception as e:
                logger.error(f"Error calculating match for job {job.id}: {str(e)}")
                continue
        
        # Sort by match score descending
        match_results.sort(key=lambda x: x.match_score, reverse=True)
        
        # Take top_k and assign ranks
        top_matches = match_results[:request.top_k]
        for idx, match in enumerate(top_matches, start=1):
            match.rank = idx
        
        # Build response
        response_data = {
            "matches": [match.dict() for match in top_matches],
            "total_jobs_analyzed": len(jobs),
            "generated_at": datetime.utcnow().isoformat(),
            "cached": False
        }
        
        # Cache result for 1 hour
        await redis_client.set(cache_key, response_data, ttl=3600)
        
        logger.info(f"Calculated {len(top_matches)} job matches for student {current_student.id}")
        
        return StudentJobMatchResponse(**response_data)
        
    except Exception as e:
        logger.error(f"Error in get_student_job_matches: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error calculating job matches: {str(e)}"
        )


@router.post("/job-candidates", response_model=JobCandidatesResponse)
async def get_job_candidates(
    request: JobCandidatesRequest,
    current_employer: Employer = Depends(get_current_employer),
    db: AsyncSession = Depends(get_db)
):
    """
    Get top matching candidates for a job posting
    
    Requires job ownership. Results cached for 1 hour.
    """
    try:
        # Verify job exists and employer owns it
        job_query = select(Job).where(Job.id == request.job_id).options(
            selectinload(Job.skills),
            selectinload(Job.employer)
        )
        job_result = await db.execute(job_query)
        job = job_result.scalar_one_or_none()
        
        if not job:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job not found"
            )
        
        if job.employer_id != current_employer.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to view candidates for this job"
            )
        
        # Check cache
        cache_key = f"matches:job:{request.job_id}:candidates:{request.top_k}"
        cached_result = await redis_client.get(cache_key)
        if cached_result:
            logger.info(f"Returning cached candidate matches for job {request.job_id}")
            cached_result["cached"] = True
            return JobCandidatesResponse(**cached_result)
        
        # Build query for eligible students
        student_query = select(Student).where(
            and_(
                Student.is_active == True,
                Student.year.in_([3, 4])  # Only 3rd and 4th year students
            )
        ).options(
            selectinload(Student.skills),
            selectinload(Student.certifications),
            selectinload(Student.projects),
            selectinload(Student.college),
            selectinload(Student.crs_history)
        )
        
        # Apply student filters if provided
        if request.student_filters:
            if "min_cgpa" in request.student_filters:
                student_query = student_query.where(
                    Student.cgpa >= request.student_filters["min_cgpa"]
                )
            if "min_crs" in request.student_filters:
                student_query = student_query.where(
                    Student.career_readiness_score >= request.student_filters["min_crs"]
                )
            
            # Filter by required_skills if provided
            if "required_skills" in request.student_filters and request.student_filters["required_skills"]:
                required_skills = request.student_filters["required_skills"]
                if isinstance(required_skills, list) and len(required_skills) > 0:
                    # Subquery: count how many required skills each student has
                    skill_count_subquery = (
                        select(StudentSkill.student_id)
                        .where(
                            and_(
                                StudentSkill.skill_name.in_([s.lower() for s in required_skills]),
                                StudentSkill.student_id == Student.id
                            )
                        )
                        .group_by(StudentSkill.student_id)
                        .having(func.count(StudentSkill.skill_name) >= len(required_skills))
                    )
                    # Only include students who have all required skills
                    student_query = student_query.where(
                        Student.id.in_(skill_count_subquery)
                    )
        
        result = await db.execute(student_query)
        students = result.scalars().all()
        
        if not students:
            return JobCandidatesResponse(
                candidates=[],
                total_candidates_analyzed=0,
                generated_at=datetime.utcnow().isoformat(),
                cached=False
            )
        
        # Use batch calculation for efficiency
        batch_results = await matching_service.batch_calculate_matches(job, students)
        
        # Check which students have already applied
        application_query = select(Application).where(
            and_(
                Application.job_id == request.job_id,
                Application.student_id.in_([student.id for student in students])
            )
        )
        app_result = await db.execute(application_query)
        applications = app_result.scalars().all()
        applied_student_ids = {app.student_id for app in applications}
        
        # Build candidate results
        candidate_results = []
        student_map = {student.id: student for student in students}
        
        for student_id, match_score, explanation_dict in batch_results[:request.top_k]:
            student = student_map.get(student_id)
            if not student:
                continue
            
            # Build explanation object
            components = []
            for comp_key, comp_data in explanation_dict.items():
                components.append(MatchComponentBreakdown(
                    component_name=comp_key.replace('_', ' ').title(),
                    score=comp_data["score"],
                    max_score=comp_data["max_score"],
                    percentage=comp_data["percentage"],
                    details=comp_data["details"]
                ))
            
            # Generate readable explanation
            readable_explanation = matching_service.generate_explanation(match_score, explanation_dict)
            
            explanation = MatchExplanation(
                overall_match_level=readable_explanation["overall_match_level"],
                match_score=match_score,
                components=components,
                strengths=readable_explanation["strengths"],
                areas_for_improvement=readable_explanation["areas_for_improvement"],
                recommendation=readable_explanation["recommendation"]
            )
            
            # Get top 5 skills
            top_skills = []
            if student.skills:
                sorted_skills = sorted(
                    student.skills,
                    key=lambda s: s.proficiency_level or 0,
                    reverse=True
                )[:5]
                top_skills = [
                    {
                        "skill_name": skill.skill_name,
                        "proficiency_level": skill.proficiency_level
                    }
                    for skill in sorted_skills
                ]
            
            candidate = CandidateMatchResult(
                student_id=student.id,
                student_name=f"{student.first_name} {student.last_name}",
                student_branch=student.branch,
                student_year=student.year,
                student_cgpa=student.cgpa,
                career_readiness_score=student.career_readiness_score,
                match_score=match_score,
                rank=len(candidate_results) + 1,
                explanation=explanation,
                top_skills=top_skills,
                has_applied=student_id in applied_student_ids
            )
            candidate_results.append(candidate)
        
        # Build response
        response_data = {
            "candidates": [candidate.dict() for candidate in candidate_results],
            "total_candidates_analyzed": len(students),
            "generated_at": datetime.utcnow().isoformat(),
            "cached": False
        }
        
        # Cache for 1 hour
        await redis_client.set(cache_key, response_data, ttl=3600)
        
        logger.info(f"Calculated {len(candidate_results)} candidate matches for job {request.job_id}")
        
        return JobCandidatesResponse(**response_data)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in get_job_candidates: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error calculating candidate matches: {str(e)}"
        )


@router.post("/explain", response_model=ExplainMatchResponse)
async def explain_match(
    request: ExplainMatchRequest,
    db: AsyncSession = Depends(get_db),
    principal: tuple = Depends(get_current_principal)
):
    """
    Get detailed explanation of match score between student and job
    
    Provides transparency into the matching algorithm.
    Students can explain their own matches, employers can explain matches for their jobs.
    """
    try:
        current_user, role = principal
        
        # Load student
        student_query = select(Student).where(Student.id == request.student_id).options(
            selectinload(Student.skills),
            selectinload(Student.certifications),
            selectinload(Student.projects),
            selectinload(Student.college),
            selectinload(Student.crs_history)
        )
        student_result = await db.execute(student_query)
        student = student_result.scalar_one_or_none()
        
        if not student:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Student not found"
            )
        
        # Load job
        job_query = select(Job).where(Job.id == request.job_id).options(
            selectinload(Job.skills),
            selectinload(Job.employer)
        )
        job_result = await db.execute(job_query)
        job = job_result.scalar_one_or_none()
        
        if not job:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job not found"
            )
        
        # Authorization check
        # Students can only explain their own matches
        if role == "student" and current_user.id != request.student_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only explain your own matches"
            )
        
        # Employers can only explain matches for their jobs
        if role == "employer" and job.employer_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only explain matches for your own job postings"
            )
        
        # Calculate match score with explanation
        match_score, explanation_dict = matching_service.calculate_match_score(student, job)
        
        # Build explanation object
        components = []
        for comp_key, comp_data in explanation_dict.items():
            components.append(MatchComponentBreakdown(
                component_name=comp_key.replace('_', ' ').title(),
                score=comp_data["score"],
                max_score=comp_data["max_score"],
                percentage=comp_data["percentage"],
                details=comp_data["details"]
            ))
        
        # Generate readable explanation
        readable_explanation = matching_service.generate_explanation(match_score, explanation_dict)
        
        explanation = MatchExplanation(
            overall_match_level=readable_explanation["overall_match_level"],
            match_score=match_score,
            components=components,
            strengths=readable_explanation["strengths"],
            areas_for_improvement=readable_explanation["areas_for_improvement"],
            recommendation=readable_explanation["recommendation"]
        )
        
        response = ExplainMatchResponse(
            student_name=f"{student.first_name} {student.last_name}",
            job_title=job.title,
            match_score=match_score,
            explanation=explanation,
            generated_at=datetime.utcnow().isoformat()
        )
        
        logger.info(f"Explained match between student {student.id} and job {job.id}")
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in explain_match: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error explaining match: {str(e)}"
        )

