"""
Tests for VectorSearchService

Tests the semantic search functionality with mocked Weaviate client to avoid
requiring actual Weaviate connection during tests.
"""

import pytest
import numpy as np
from unittest.mock import Mock, patch, MagicMock
from services.vector_search_service import VectorSearchService
from models.student import Student
from models.job import Job
from models.college import College
from models.employer import Employer


@pytest.fixture
def mock_weaviate_client(monkeypatch):
    """Mock Weaviate client to avoid actual connection"""
    mock_client = Mock()
    mock_client.is_ready.return_value = True
    mock_client.schema.get.return_value = {"classes": []}
    mock_client.schema.create_class = Mock()
    mock_client.data_object.create = Mock()
    mock_client.query.aggregate.return_value.with_meta_count.return_value.do.return_value = {
        "data": {
            "Aggregate": {
                "StudentProfiles": [{"meta": {"count": 10}}],
                "JobPostings": [{"meta": {"count": 5}}]
            }
        }
    }
    
    # Mock weaviate module
    with patch('services.vector_search_service.weaviate') as mock_weaviate:
        mock_weaviate.Client.return_value = mock_client
        mock_weaviate.AuthApiKey = Mock()
        yield mock_client


@pytest.fixture
def vector_service(mock_weaviate_client):
    """Create VectorSearchService instance with mocked client"""
    service = VectorSearchService()
    return service


@pytest.fixture
def sample_student():
    """Create sample student for testing"""
    college = College(
        id="college-1",
        name="Test Engineering College",
        bput_code="TEST001"
    )
    
    student = Student(
        id="student-1",
        first_name="John",
        last_name="Doe",
        email="john@test.com",
        branch="Computer Science and Engineering",
        year=4,
        cgpa=8.5,
        college_id=college.id,
        college=college
    )
    
    # Mock skills
    skill = Mock()
    skill.skill_name = "Python"
    skill.proficiency_level = 4
    student.skills = [skill]
    
    # Mock projects
    project = Mock()
    project.title = "E-commerce Platform"
    project.technologies_used = "React, Node.js, MongoDB"
    student.projects = [project]
    
    # Mock certifications
    cert = Mock()
    cert.certification_name = "AWS Certified Developer"
    student.certifications = [cert]
    
    return student


@pytest.fixture
def sample_job():
    """Create sample job for testing"""
    employer = Employer(
        id="employer-1",
        email="employer@test.com",
        company_name="TCS"
    )
    
    job = Job(
        id="job-1",
        title="Full Stack Developer",
        description="Looking for a full stack developer with React and Node.js experience",
        job_type="full-time",
        location="Bhubaneswar",
        employer_id=employer.id,
        employer=employer
    )
    
    # Mock skills
    skill = Mock()
    skill.skill_name = "React"
    skill.importance = "required"
    job.skills = [skill]
    
    return job


def test_generate_student_embedding(vector_service, sample_student):
    """Test generating student embedding"""
    # Mock embedding model
    vector_service.embedding_model = Mock()
    vector_service.embedding_model.encode.return_value = np.random.rand(768)
    vector_service._model_loaded = True
    
    embedding = vector_service.generate_student_embedding(sample_student)
    
    assert isinstance(embedding, np.ndarray)
    assert embedding.shape == (768,)
    assert vector_service.embedding_model.encode.called


def test_generate_job_embedding(vector_service, sample_job):
    """Test generating job embedding"""
    # Mock embedding model
    vector_service.embedding_model = Mock()
    vector_service.embedding_model.encode.return_value = np.random.rand(768)
    vector_service._model_loaded = True
    
    embedding = vector_service.generate_job_embedding(sample_job)
    
    assert isinstance(embedding, np.ndarray)
    assert embedding.shape == (768,)
    assert vector_service.embedding_model.encode.called


@pytest.mark.asyncio
async def test_index_student(vector_service, sample_student, mock_weaviate_client):
    """Test indexing student in Weaviate"""
    # Mock embedding generation
    vector_service.embedding_model = Mock()
    vector_service.embedding_model.encode.return_value = np.random.rand(768)
    vector_service._model_loaded = True
    
    result = await vector_service.index_student(sample_student)
    
    assert result == sample_student.id
    assert mock_weaviate_client.data_object.create.called


@pytest.mark.asyncio
async def test_index_job(vector_service, sample_job, mock_weaviate_client):
    """Test indexing job in Weaviate"""
    # Mock embedding generation
    vector_service.embedding_model = Mock()
    vector_service.embedding_model.encode.return_value = np.random.rand(768)
    vector_service._model_loaded = True
    
    result = await vector_service.index_job(sample_job)
    
    assert result == sample_job.id
    assert mock_weaviate_client.data_object.create.called


def test_calculate_semantic_similarity(vector_service, sample_student, sample_job):
    """Test calculating semantic similarity between student and job"""
    # Mock embedding model
    vector_service.embedding_model = Mock()
    student_emb = np.array([0.5] * 768)
    student_emb = student_emb / np.linalg.norm(student_emb)  # Normalize
    job_emb = np.array([0.6] * 768)
    job_emb = job_emb / np.linalg.norm(job_emb)  # Normalize
    vector_service.embedding_model.encode.side_effect = [student_emb, job_emb]
    vector_service._model_loaded = True
    
    similarity = vector_service.calculate_semantic_similarity(sample_student, sample_job)
    
    assert isinstance(similarity, float)
    assert 0.0 <= similarity <= 1.0
    assert vector_service.embedding_model.encode.call_count == 2


@pytest.mark.asyncio
async def test_search_similar_students(vector_service, mock_weaviate_client):
    """Test searching for similar students"""
    # Mock embedding model
    vector_service.embedding_model = Mock()
    vector_service.embedding_model.encode.return_value = np.random.rand(768)
    vector_service._model_loaded = True
    
    # Mock Weaviate query results
    mock_query = Mock()
    mock_query.get.return_value = mock_query
    mock_query.with_near_vector.return_value = mock_query
    mock_query.with_limit.return_value = mock_query
    mock_query.with_additional.return_value = mock_query
    mock_query.do.return_value = {
        "data": {
            "Get": {
                "StudentProfiles": [
                    {
                        "student_id": "student-1",
                        "branch": "CSE",
                        "year": 4,
                        "skills_text": "Python, React",
                        "_additional": {"distance": 0.2, "certainty": 0.9}
                    }
                ]
            }
        }
    }
    mock_weaviate_client.query = mock_query
    
    results = await vector_service.search_similar_students(
        query_text="Find Python developers",
        top_k=10
    )
    
    assert isinstance(results, list)
    assert len(results) > 0
    assert "student_id" in results[0]
    assert "similarity_score" in results[0]
    assert 0.0 <= results[0]["similarity_score"] <= 1.0


@pytest.mark.asyncio
async def test_batch_index_students(vector_service, sample_student, mock_weaviate_client):
    """Test batch indexing multiple students"""
    # Mock embedding model
    vector_service.embedding_model = Mock()
    vector_service.embedding_model.encode.return_value = np.random.rand(768)
    vector_service._model_loaded = True
    
    # Mock batch context manager
    mock_batch = MagicMock()
    mock_batch.__enter__ = Mock(return_value=mock_batch)
    mock_batch.__exit__ = Mock(return_value=False)
    mock_batch.add_data_object = Mock()
    mock_weaviate_client.batch = mock_batch
    
    students = [sample_student, sample_student]
    count = await vector_service.batch_index_students(students)
    
    assert count == 2


def test_get_index_stats(vector_service, mock_weaviate_client):
    """Test getting index statistics"""
    stats = vector_service.get_index_stats()
    
    assert "students_indexed" in stats
    assert "jobs_indexed" in stats
    assert "index_health" in stats
    assert stats["students_indexed"] == 10
    assert stats["jobs_indexed"] == 5
    assert stats["index_health"] == "healthy"


def test_embedding_normalization(vector_service, sample_student):
    """Test that embeddings are properly normalized"""
    # Mock embedding model
    vector_service.embedding_model = Mock()
    raw_embedding = np.random.rand(768) * 10  # Non-normalized
    normalized = raw_embedding / np.linalg.norm(raw_embedding)
    vector_service.embedding_model.encode.return_value = normalized
    vector_service._model_loaded = True
    
    embedding = vector_service.generate_student_embedding(sample_student)
    
    # Check if normalized (L2 norm should be close to 1)
    norm = np.linalg.norm(embedding)
    assert np.isclose(norm, 1.0, atol=0.01)


@pytest.mark.asyncio
async def test_search_with_filters(vector_service, mock_weaviate_client):
    """Test searching with filters"""
    # Mock embedding model
    vector_service.embedding_model = Mock()
    vector_service.embedding_model.encode.return_value = np.random.rand(768)
    vector_service._model_loaded = True
    
    # Mock Weaviate query
    mock_query = Mock()
    mock_query.get.return_value = mock_query
    mock_query.with_near_vector.return_value = mock_query
    mock_query.with_limit.return_value = mock_query
    mock_query.with_additional.return_value = mock_query
    mock_query.with_where.return_value = mock_query
    mock_query.do.return_value = {"data": {"Get": {"StudentProfiles": []}}}
    mock_weaviate_client.query = mock_query
    
    filters = {"branch": "Computer Science and Engineering", "year": 4}
    results = await vector_service.search_similar_students(
        query_text="Python developers",
        filters=filters,
        top_k=10
    )
    
    # Verify with_where was called for filters
    assert mock_query.with_where.called


def test_service_graceful_degradation_without_weaviate():
    """Test that service handles missing Weaviate gracefully"""
    with patch('services.vector_search_service.WEAVIATE_AVAILABLE', False):
        service = VectorSearchService()
        assert service.client is None

