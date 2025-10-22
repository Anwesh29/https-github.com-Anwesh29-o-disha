"""
Tests for Semantic Search API endpoints
"""

import pytest
import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import Mock, patch
from fastapi import status

from main import fastapi_app as app
from models.student import Student
from models.employer import Employer
from models.job import Job
from core.security import create_access_token


@pytest.fixture
def employer_token_for_search(test_employer: Employer) -> str:
    """Create access token for employer"""
    return create_access_token(
        data={"sub": test_employer.id, "user_type": "employer"}
    )


@pytest.fixture
def mock_vector_service():
    """Mock VectorSearchService"""
    mock = Mock()
    mock.client = Mock()  # Simulate Weaviate connection
    mock.search_similar_students.return_value = [
        {
            "student_id": "student-1",
            "similarity_score": 0.85,
            "metadata": {
                "branch": "CSE",
                "year": 4,
                "skills_text": "Python, React"
            }
        }
    ]
    mock.get_index_stats.return_value = {
        "students_indexed": 100,
        "jobs_indexed": 50,
        "index_health": "healthy"
    }
    return mock


@pytest.mark.asyncio
async def test_semantic_search_students(
    client: AsyncClient,
    employer_token_for_search: str,
    test_student: Student,
    mock_vector_service,
    monkeypatch
):
    """Test semantic search for students"""
    # Mock vector service in app state
    app.state.vector_search_service = mock_vector_service
    app.state.matching_service = Mock()
    
    response = await client.post(
        "/api/search/semantic",
        json={
            "query_text": "Find Python developers with React experience",
            "search_type": "students",
            "top_k": 10,
            "include_match_scores": False
        },
        headers={"Authorization": f"Bearer {employer_token_for_search}"}
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "results" in data
    assert "query_text" in data
    assert data["search_type"] == "students"
    assert isinstance(data["results"], list)


@pytest.mark.asyncio
async def test_semantic_search_without_auth(client: AsyncClient):
    """Test semantic search without authentication"""
    response = await client.post(
        "/api/search/semantic",
        json={
            "query_text": "Find developers",
            "search_type": "students",
            "top_k": 10
        }
    )
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_semantic_search_invalid_role(
    client: AsyncClient,
    student_token: str,
    mock_vector_service
):
    """Test semantic search with invalid role (student searching for students)"""
    app.state.vector_search_service = mock_vector_service
    
    response = await client.post(
        "/api/search/semantic",
        json={
            "query_text": "Find students",
            "search_type": "students",
            "top_k": 10
        },
        headers={"Authorization": f"Bearer {student_token}"}
    )
    
    assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.asyncio
async def test_semantic_search_with_filters(
    client: AsyncClient,
    employer_token_for_search: str,
    mock_vector_service
):
    """Test semantic search with filters"""
    app.state.vector_search_service = mock_vector_service
    app.state.matching_service = Mock()
    
    response = await client.post(
        "/api/search/semantic",
        json={
            "query_text": "Find Python developers",
            "search_type": "students",
            "filters": {"branch": "Computer Science and Engineering", "year": 4},
            "top_k": 10,
            "include_match_scores": False
        },
        headers={"Authorization": f"Bearer {employer_token_for_search}"}
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["filters_applied"] is not None


@pytest.mark.asyncio
async def test_semantic_search_query_validation(
    client: AsyncClient,
    employer_token_for_search: str
):
    """Test semantic search query validation"""
    response = await client.post(
        "/api/search/semantic",
        json={
            "query_text": "ab",  # Too short (min 3 chars)
            "search_type": "students",
            "top_k": 10
        },
        headers={"Authorization": f"Bearer {employer_token_for_search}"}
    )
    
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


@pytest.mark.asyncio
async def test_get_index_status(
    client: AsyncClient,
    employer_token_for_search: str,
    mock_vector_service
):
    """Test getting index status"""
    app.state.vector_search_service = mock_vector_service
    
    response = await client.get(
        "/api/search/index-status",
        headers={"Authorization": f"Bearer {employer_token_for_search}"}
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "students_indexed" in data
    assert "jobs_indexed" in data
    assert "index_health" in data
    assert data["students_indexed"] == 100
    assert data["jobs_indexed"] == 50


@pytest.mark.asyncio
async def test_get_index_status_without_auth(client: AsyncClient):
    """Test getting index status without authentication"""
    response = await client.get("/api/search/index-status")
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_reindex_endpoint(
    client: AsyncClient,
    employer_token_for_search: str,
    mock_vector_service
):
    """Test reindexing endpoint"""
    app.state.vector_search_service = mock_vector_service
    
    # Mock Celery tasks
    with patch('routers.search.batch_index_all_students_task') as mock_students_task, \
         patch('routers.search.batch_index_all_jobs_task') as mock_jobs_task:
        
        mock_students_task.delay.return_value.id = "task-1"
        mock_jobs_task.delay.return_value.id = "task-2"
        
        response = await client.post(
            "/api/search/reindex",
            json={"entity_type": "all"},
            headers={"Authorization": f"Bearer {employer_token_for_search}"}
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "task_ids" in data
        assert "entities_to_reindex" in data
        assert len(data["task_ids"]) == 2


@pytest.mark.asyncio
async def test_reindex_students_only(
    client: AsyncClient,
    employer_token_for_search: str,
    mock_vector_service
):
    """Test reindexing students only"""
    app.state.vector_search_service = mock_vector_service
    
    with patch('routers.search.batch_index_all_students_task') as mock_task:
        mock_task.delay.return_value.id = "task-1"
        
        response = await client.post(
            "/api/search/reindex",
            json={"entity_type": "students"},
            headers={"Authorization": f"Bearer {employer_token_for_search}"}
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data["task_ids"]) == 1
        assert "students" in data["entities_to_reindex"]
        assert "jobs" not in data["entities_to_reindex"]


@pytest.mark.asyncio
async def test_semantic_search_service_unavailable(
    client: AsyncClient,
    employer_token_for_search: str
):
    """Test semantic search when service is unavailable"""
    # Remove vector_search_service from app state
    if hasattr(app.state, 'vector_search_service'):
        delattr(app.state, 'vector_search_service')
    
    response = await client.post(
        "/api/search/semantic",
        json={
            "query_text": "Find developers",
            "search_type": "students",
            "top_k": 10
        },
        headers={"Authorization": f"Bearer {employer_token_for_search}"}
    )
    
    assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE


@pytest.mark.asyncio
async def test_semantic_search_caching(
    client: AsyncClient,
    employer_token_for_search: str,
    mock_vector_service,
    monkeypatch
):
    """Test that semantic search results are cached"""
    app.state.vector_search_service = mock_vector_service
    app.state.matching_service = Mock()
    
    # Mock Redis client
    mock_redis = Mock()
    mock_redis.get.return_value = None  # First call: cache miss
    mock_redis.set.return_value = True
    
    with patch('routers.search.redis_client', mock_redis):
        # First request: cache miss
        response1 = await client.post(
            "/api/search/semantic",
            json={
                "query_text": "Python developers",
                "search_type": "students",
                "top_k": 10,
                "include_match_scores": False
            },
            headers={"Authorization": f"Bearer {employer_token_for_search}"}
        )
        
        assert response1.status_code == status.HTTP_200_OK
        assert mock_redis.set.called  # Results should be cached
        
        # Second request: simulate cache hit
        cached_result = response1.json()
        cached_result["cached"] = True
        mock_redis.get.return_value = cached_result
        
        response2 = await client.post(
            "/api/search/semantic",
            json={
                "query_text": "Python developers",
                "search_type": "students",
                "top_k": 10,
                "include_match_scores": False
            },
            headers={"Authorization": f"Bearer {employer_token_for_search}"}
        )
        
        assert response2.status_code == status.HTTP_200_OK
        data = response2.json()
        assert data.get("cached") is True


@pytest.mark.asyncio
async def test_semantic_search_top_k_limit(
    client: AsyncClient,
    employer_token_for_search: str,
    mock_vector_service
):
    """Test semantic search top_k parameter limits"""
    app.state.vector_search_service = mock_vector_service
    app.state.matching_service = Mock()
    
    # Test exceeding max limit
    response = await client.post(
        "/api/search/semantic",
        json={
            "query_text": "Find developers",
            "search_type": "students",
            "top_k": 150,  # Exceeds max of 100
            "include_match_scores": False
        },
        headers={"Authorization": f"Bearer {employer_token_for_search}"}
    )
    
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


@pytest.mark.asyncio
async def test_semantic_search_processing_time(
    client: AsyncClient,
    employer_token_for_search: str,
    mock_vector_service
):
    """Test that processing time is returned"""
    app.state.vector_search_service = mock_vector_service
    app.state.matching_service = Mock()
    
    response = await client.post(
        "/api/search/semantic",
        json={
            "query_text": "Python developers",
            "search_type": "students",
            "top_k": 10,
            "include_match_scores": False
        },
        headers={"Authorization": f"Bearer {employer_token_for_search}"}
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "processing_time_ms" in data
    assert isinstance(data["processing_time_ms"], int)
    assert data["processing_time_ms"] >= 0

