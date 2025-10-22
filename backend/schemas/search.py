"""
Pydantic schemas for Semantic Search endpoints
"""

from pydantic import BaseModel, Field, field_validator
from typing import List, Dict, Optional, Literal
from datetime import datetime
from enum import Enum


class SearchType(str, Enum):
    """Type of entity to search for"""
    students = "students"
    jobs = "jobs"


class SemanticSearchRequest(BaseModel):
    """Request schema for semantic search endpoint"""
    query_text: str = Field(
        ...,
        min_length=3,
        max_length=500,
        description="Natural language search query",
        examples=[
            "Find students who know React and have built e-commerce projects",
            "Full stack developers with Python and cloud experience"
        ]
    )
    search_type: SearchType = Field(
        ...,
        description="What to search for: 'students' or 'jobs'"
    )
    filters: Optional[Dict] = Field(
        default=None,
        description="Optional filters: branch, year, location, job_type, min_crs, etc.",
        examples=[
            {"branch": "Computer Science and Engineering", "year": 4},
            {"job_type": "full-time", "location": "Bhubaneswar"}
        ]
    )
    top_k: int = Field(
        default=20,
        ge=1,
        le=100,
        description="Number of results to return"
    )
    include_match_scores: bool = Field(
        default=False,
        description="Whether to calculate full hybrid match scores (slower) or just semantic similarity (faster). For students search, requires job context to compute match scores."
    )
    
    @field_validator('query_text')
    @classmethod
    def validate_query_text(cls, v: str) -> str:
        """Validate and clean query text"""
        if not v or not v.strip():
            raise ValueError("Query text cannot be empty")
        return v.strip()


class SemanticSearchResult(BaseModel):
    """Single search result from semantic search"""
    id: str = Field(..., description="Student ID or Job ID")
    semantic_similarity: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Semantic similarity score (0-1)"
    )
    match_score: Optional[int] = Field(
        default=None,
        ge=0,
        le=100,
        description="Full hybrid match score (0-100) if include_match_scores=True"
    )
    result_type: Literal["student", "job"] = Field(
        ...,
        description="Type of result: 'student' or 'job'"
    )
    rank: int = Field(
        ...,
        ge=1,
        description="Rank in results (1 = best match)"
    )
    metadata: Dict = Field(
        ...,
        description="Basic metadata (name, branch, year for students; title, company for jobs)",
        examples=[
            {"name": "John Doe", "branch": "CSE", "year": 4, "cgpa": 8.5, "crs": 85},
            {"title": "Software Engineer", "company": "TCS", "location": "Bhubaneswar", "job_type": "full-time"}
        ]
    )
    explanation: Optional[str] = Field(
        default=None,
        description="Why this result matched the query"
    )


class SemanticSearchResponse(BaseModel):
    """Response schema for semantic search endpoint"""
    results: List[SemanticSearchResult] = Field(
        ...,
        description="Ranked search results"
    )
    query_text: str = Field(
        ...,
        description="Original query for reference"
    )
    total_results: int = Field(
        ...,
        description="Total results found before top_k limit"
    )
    search_type: SearchType = Field(
        ...,
        description="Type of search performed"
    )
    generated_at: str = Field(
        ...,
        description="ISO timestamp when results were generated"
    )
    cached: bool = Field(
        default=False,
        description="Whether results came from cache"
    )
    processing_time_ms: Optional[int] = Field(
        default=None,
        description="Time taken for search in milliseconds (for performance monitoring)"
    )
    filters_applied: Optional[Dict] = Field(
        default=None,
        description="Filters that were applied to the search"
    )


class IndexStatusResponse(BaseModel):
    """Response schema for index status endpoint"""
    students_indexed: int = Field(
        ...,
        description="Count of students in Weaviate vector database"
    )
    jobs_indexed: int = Field(
        ...,
        description="Count of jobs in Weaviate vector database"
    )
    last_updated: Optional[str] = Field(
        default=None,
        description="Last indexing timestamp (ISO format)"
    )
    index_health: Literal["healthy", "degraded", "unavailable"] = Field(
        ...,
        description="Overall health of the vector database index"
    )
    details: Optional[Dict] = Field(
        default=None,
        description="Additional index statistics and information"
    )


class ReindexRequest(BaseModel):
    """Request schema for reindexing operation"""
    entity_type: Optional[Literal["students", "jobs", "all"]] = Field(
        default="all",
        description="What to reindex: 'students', 'jobs', or 'all'"
    )
    force: bool = Field(
        default=False,
        description="Force reindexing even if index appears healthy"
    )


class ReindexResponse(BaseModel):
    """Response schema for reindexing operation"""
    message: str = Field(
        ...,
        description="Status message"
    )
    task_ids: List[str] = Field(
        ...,
        description="Celery task IDs for tracking progress"
    )
    entities_to_reindex: Dict[str, int] = Field(
        ...,
        description="Count of entities that will be reindexed",
        examples=[{"students": 1000, "jobs": 200}]
    )
    started_at: str = Field(
        ...,
        description="ISO timestamp when reindexing was started"
    )

