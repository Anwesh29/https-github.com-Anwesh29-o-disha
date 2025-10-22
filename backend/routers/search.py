"""
Semantic Search Router

Provides AI-powered natural language search endpoints:
1. Semantic search for students or jobs using BERT embeddings
2. Index status and monitoring
3. Reindexing operations
"""

import logging
import hashlib
import time
import json
from typing import Optional, Dict
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
from sqlalchemy.orm import selectinload

from database import get_db
from models.student import Student
from models.job import Job
from models.employer import Employer
from models.university_admin import UniversityAdmin
from schemas.search import (
    SemanticSearchRequest,
    SemanticSearchResponse,
    SemanticSearchResult,
    IndexStatusResponse,
    ReindexRequest,
    ReindexResponse,
)
from core.deps import get_current_principal
from services.vector_search_service import VectorSearchService
from services.matching_service import MatchingService
from services.redis_client import RedisClient
from tasks import batch_index_all_students_task, batch_index_all_jobs_task

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/search", tags=["Semantic Search"])

# Initialize services
redis_client = RedisClient()


def get_vector_search_service(request: Request) -> VectorSearchService:
    """Dependency to get VectorSearchService from app state"""
    if not hasattr(request.app.state, "vector_search_service"):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Semantic search service not available"
        )
    return request.app.state.vector_search_service


def get_matching_service(request: Request) -> MatchingService:
    """Dependency to get MatchingService from app state"""
    if not hasattr(request.app.state, "matching_service"):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Matching service not available"
        )
    return request.app.state.matching_service


@router.post("/semantic", response_model=SemanticSearchResponse)
async def semantic_search(
    search_request: SemanticSearchRequest,
    current_user: tuple = Depends(get_current_principal),
    vector_service: VectorSearchService = Depends(get_vector_search_service),
    matching_service: MatchingService = Depends(get_matching_service),
    db: AsyncSession = Depends(get_db)
):
    """
    Semantic search using natural language queries
    
    Supports:
    - Employers searching for students
    - Students searching for jobs (if bidirectional search enabled)
    - University admins searching for students
    
    Returns ranked results with semantic similarity scores and optional
    full hybrid match scores.
    """
    try:
        user, role = current_user
        
        # Validate search_type matches user role
        if search_request.search_type == "students":
            if role not in ["employer", "university_admin"]:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Only employers and university admins can search students"
                )
        elif search_request.search_type == "jobs":
            if role not in ["student"]:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Only students can search jobs"
                )
        
        # Generate cache key based on query hash with deterministic filter serialization
        query_hash = hashlib.md5(search_request.query_text.encode()).hexdigest()[:16]
        filters_hash = hashlib.md5(
            json.dumps(search_request.filters, sort_keys=True).encode()
        ).hexdigest()[:8] if search_request.filters else "none"
        cache_key = f"search:semantic:{query_hash}:{filters_hash}:{search_request.search_type}:{search_request.top_k}"
        
        # Check cache
        try:
            cached_result = await redis_client.get(cache_key)
            if cached_result:
                logger.info(f"Returning cached semantic search results for query: {search_request.query_text[:50]}")
                cached_result["cached"] = True
                return SemanticSearchResponse(**cached_result)
        except Exception as e:
            logger.warning(f"Cache retrieval failed: {e}")
        
        # Start timer
        start_time = time.time()
        
        # Perform semantic search
        if search_request.search_type == "students":
            semantic_results = await vector_service.search_similar_students(
                query_text=search_request.query_text,
                filters=search_request.filters,
                top_k=search_request.top_k
            )
        else:  # jobs
            semantic_results = await vector_service.search_similar_jobs(
                query_text=search_request.query_text,
                filters=search_request.filters,
                top_k=search_request.top_k
            )
        
        # Build response results
        results = []
        
        # Override include_match_scores for students search (requires job context)
        if search_request.search_type == "students" and search_request.include_match_scores:
            logger.info("Match scores not available for students search without job context. Returning semantic similarity only.")
            search_request.include_match_scores = False
        
        if search_request.include_match_scores and search_request.search_type == "students":
            # Load full student objects and calculate hybrid match scores
            # This requires a job context - for now, we'll skip full match scores
            # and just return semantic similarity
            
            for idx, sem_result in enumerate(semantic_results, 1):
                student_id = sem_result.get("student_id")
                
                # Load student for metadata with eager loading to avoid N+1
                student_query = select(Student).where(Student.id == student_id).options(
                    selectinload(Student.skills),
                    selectinload(Student.college),
                    selectinload(Student.crs_history)
                )
                student_result = await db.execute(student_query)
                student = student_result.scalar_one_or_none()
                
                if student:
                    # Get CRS from student - use career_readiness_score property if available, otherwise from history
                    crs = student.career_readiness_score if hasattr(student, 'career_readiness_score') and student.career_readiness_score is not None else (student.crs_history[-1].total_score if student.crs_history else None)
                    
                    metadata = {
                        "name": f"{student.first_name} {student.last_name}",
                        "branch": student.branch,
                        "year": student.year,
                        "cgpa": student.cgpa,
                        "crs": crs,
                        "college": student.college.name if student.college else None,
                        "top_skills": [
                            {"skill_name": s.skill_name, "proficiency": s.proficiency_level}
                            for s in sorted(student.skills, key=lambda x: x.proficiency_level, reverse=True)[:5]
                        ] if student.skills else []
                    }
                    
                    results.append(SemanticSearchResult(
                        id=student_id,
                        semantic_similarity=sem_result.get("similarity_score", 0.0),
                        match_score=None,  # Would need job context
                        result_type="student",
                        rank=idx,
                        metadata=metadata,
                        explanation=f"Semantic similarity: {sem_result.get('similarity_score', 0.0):.2%}"
                    ))
        
        elif search_request.include_match_scores and search_request.search_type == "jobs":
            # Load full job objects and calculate hybrid match scores
            student = user if role == "student" else None
            
            for idx, sem_result in enumerate(semantic_results, 1):
                job_id = sem_result.get("job_id")
                
                # Load job for metadata and matching
                job_query = select(Job).where(Job.id == job_id).options(
                    selectinload(Job.skills),
                    selectinload(Job.employer)
                )
                job_result = await db.execute(job_query)
                job = job_result.scalar_one_or_none()
                
                if job:
                    match_score = None
                    if student:
                        # Calculate full hybrid match score
                        try:
                            match_score, _ = matching_service.calculate_match_score(student, job)
                        except Exception as e:
                            logger.error(f"Failed to calculate match score: {e}")
                    
                    metadata = {
                        "title": job.title,
                        "company": job.employer.company_name if job.employer else "Unknown",
                        "location": job.location,
                        "job_type": job.job_type,
                        "salary_range": f"₹{job.salary_min/100000:.1f}L - ₹{job.salary_max/100000:.1f}L" if job.salary_min and job.salary_max else None,
                        "required_skills": [
                            s.skill_name for s in job.skills if s.importance == "required"
                        ] if job.skills else []
                    }
                    
                    results.append(SemanticSearchResult(
                        id=job_id,
                        semantic_similarity=sem_result.get("similarity_score", 0.0),
                        match_score=match_score,
                        result_type="job",
                        rank=idx,
                        metadata=metadata,
                        explanation=f"Semantic match: {sem_result.get('similarity_score', 0.0):.2%}" + 
                                  (f", Hybrid score: {match_score}" if match_score else "")
                    ))
        
        else:
            # Fast mode: Just return semantic similarity without full objects
            for idx, sem_result in enumerate(semantic_results, 1):
                entity_id = sem_result.get("student_id") if search_request.search_type == "students" else sem_result.get("job_id")
                
                results.append(SemanticSearchResult(
                    id=entity_id,
                    semantic_similarity=sem_result.get("similarity_score", 0.0),
                    match_score=None,
                    result_type=search_request.search_type.rstrip('s'),  # "students" -> "student"
                    rank=idx,
                    metadata=sem_result.get("metadata", {}),
                    explanation=f"Semantic similarity: {sem_result.get('similarity_score', 0.0):.2%}"
                ))
        
        # Calculate processing time
        processing_time_ms = int((time.time() - start_time) * 1000)
        
        # Build response
        response = SemanticSearchResponse(
            results=results,
            query_text=search_request.query_text,
            total_results=len(semantic_results),
            search_type=search_request.search_type,
            generated_at=datetime.utcnow().isoformat(),
            cached=False,
            processing_time_ms=processing_time_ms,
            filters_applied=search_request.filters
        )
        
        # Cache results for 1 hour
        try:
            await redis_client.set(cache_key, response.model_dump(), ttl=3600)
            logger.info(f"Cached semantic search results for query: {search_request.query_text[:50]}")
        except Exception as e:
            logger.warning(f"Cache storage failed: {e}")
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Semantic search failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Semantic search failed: {str(e)}"
        )


@router.get("/index-status", response_model=IndexStatusResponse)
async def get_index_status(
    vector_service: VectorSearchService = Depends(get_vector_search_service),
    current_user: tuple = Depends(get_current_principal)
):
    """
    Get vector database index statistics
    
    Returns count of indexed students and jobs, index health status.
    Available to all authenticated users.
    """
    try:
        stats = vector_service.get_index_stats()
        
        return IndexStatusResponse(
            students_indexed=stats.get("students_indexed", 0),
            jobs_indexed=stats.get("jobs_indexed", 0),
            last_updated=datetime.utcnow().isoformat(),
            index_health=stats.get("index_health", "unknown"),
            details={
                "weaviate_available": vector_service.client is not None,
                "model_loaded": vector_service._model_loaded,
            }
        )
    except Exception as e:
        logger.error(f"Failed to get index status: {str(e)}", exc_info=True)
        return IndexStatusResponse(
            students_indexed=0,
            jobs_indexed=0,
            last_updated=None,
            index_health="unavailable",
            details={"error": str(e)}
        )


@router.post("/reindex", response_model=ReindexResponse)
async def reindex_vectors(
    reindex_request: ReindexRequest,
    current_user: tuple = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db)
):
    """
    Trigger full reindexing of students and/or jobs
    
    This is an admin operation that enqueues background tasks to regenerate
    all embeddings. Use for initial setup or recovery.
    
    Note: In production, add admin role check
    """
    try:
        user, role = current_user
        
        # TODO: Add admin role check
        # For now, allow all authenticated users (should restrict in production)
        
        task_ids = []
        entities_to_reindex = {}
        
        if reindex_request.entity_type in ["students", "all"]:
            # Count students
            student_count_query = select(func.count(Student.id)).where(Student.is_active == True)
            result = await db.execute(student_count_query)
            student_count = result.scalar()
            
            # Enqueue batch indexing task
            task = batch_index_all_students_task.delay()
            task_ids.append(task.id)
            entities_to_reindex["students"] = student_count
            logger.info(f"Enqueued batch indexing for {student_count} students")
        
        if reindex_request.entity_type in ["jobs", "all"]:
            # Count jobs
            job_count_query = select(func.count(Job.id)).where(Job.status == "active")
            result = await db.execute(job_count_query)
            job_count = result.scalar()
            
            # Enqueue batch indexing task
            task = batch_index_all_jobs_task.delay()
            task_ids.append(task.id)
            entities_to_reindex["jobs"] = job_count
            logger.info(f"Enqueued batch indexing for {job_count} jobs")
        
        return ReindexResponse(
            message=f"Reindexing started for {reindex_request.entity_type}",
            task_ids=task_ids,
            entities_to_reindex=entities_to_reindex,
            started_at=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        logger.error(f"Reindexing failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Reindexing failed: {str(e)}"
        )

