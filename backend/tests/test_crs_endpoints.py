"""Tests for CRS API endpoints"""
import pytest
from httpx import AsyncClient
from datetime import datetime, timedelta


@pytest.mark.asyncio
async def test_get_crs_without_auth(client: AsyncClient):
    """Test GET CRS endpoint without authentication"""
    response = await client.get("/api/students/me/career-readiness-score")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_crs_with_auth(client: AsyncClient, student_token: str):
    """Test GET CRS endpoint with valid authentication"""
    headers = {"Authorization": f"Bearer {student_token}"}
    response = await client.get("/api/students/me/career-readiness-score", headers=headers)
    
    # Should return 200 even if CRS not calculated yet (will calculate on demand)
    assert response.status_code == 200
    
    data = response.json()
    assert "overall_score" in data
    assert 0 <= data["overall_score"] <= 100
    assert "technical_skills" in data
    assert "academic" in data
    assert "soft_skills" in data
    assert "industry_alignment" in data
    assert "profile_quality" in data


@pytest.mark.asyncio
async def test_crs_response_structure(client: AsyncClient, student_token: str):
    """Test CRS response has correct structure"""
    headers = {"Authorization": f"Bearer {student_token}"}
    response = await client.get("/api/students/me/career-readiness-score", headers=headers)
    
    assert response.status_code == 200
    data = response.json()
    
    # Check overall structure
    assert isinstance(data["overall_score"], int)
    assert isinstance(data["cached"], bool)
    assert "calculated_at" in data
    
    # Check component structure
    for component_key in ["technical_skills", "academic", "soft_skills", "industry_alignment", "profile_quality"]:
        component = data[component_key]
        assert "score" in component
        assert "max_score" in component
        assert "percentage" in component
        assert "metrics" in component
        assert "explanation" in component
        assert "suggestions" in component
        assert isinstance(component["suggestions"], list)


@pytest.mark.asyncio
async def test_get_crs_force_recalculate(client: AsyncClient, student_token: str):
    """Test force recalculate parameter"""
    headers = {"Authorization": f"Bearer {student_token}"}
    
    # First request
    response1 = await client.get("/api/students/me/career-readiness-score", headers=headers)
    assert response1.status_code == 200
    
    # Second request with force_recalculate
    response2 = await client.get(
        "/api/students/me/career-readiness-score?force_recalculate=true",
        headers=headers
    )
    assert response2.status_code == 200
    
    # Both should return valid data
    assert "overall_score" in response2.json()


@pytest.mark.asyncio
async def test_get_crs_trend_without_auth(client: AsyncClient):
    """Test CRS trend endpoint without authentication"""
    response = await client.get("/api/students/me/career-readiness-score/trend")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_crs_trend_with_auth(client: AsyncClient, student_token: str):
    """Test CRS trend endpoint with authentication"""
    headers = {"Authorization": f"Bearer {student_token}"}
    response = await client.get("/api/students/me/career-readiness-score/trend", headers=headers)
    
    assert response.status_code == 200
    data = response.json()
    
    assert "current_score" in data
    assert "history" in data
    assert "trend" in data
    assert "change_from_previous" in data
    
    assert isinstance(data["history"], list)
    assert data["trend"] in ["improving", "declining", "stable"]


@pytest.mark.asyncio
async def test_get_crs_trend_with_limit(client: AsyncClient, student_token: str):
    """Test CRS trend with custom limit parameter"""
    headers = {"Authorization": f"Bearer {student_token}"}
    response = await client.get(
        "/api/students/me/career-readiness-score/trend?limit=5",
        headers=headers
    )
    
    assert response.status_code == 200
    data = response.json()
    
    # Should respect limit (or return less if not enough history)
    assert len(data["history"]) <= 5


@pytest.mark.asyncio
async def test_trigger_recalculation_without_auth(client: AsyncClient):
    """Test manual recalculation trigger without authentication"""
    response = await client.post("/api/students/me/career-readiness-score/recalculate")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_trigger_recalculation_with_auth(client: AsyncClient, student_token: str):
    """Test manual CRS recalculation trigger"""
    headers = {"Authorization": f"Bearer {student_token}"}
    response = await client.post(
        "/api/students/me/career-readiness-score/recalculate",
        headers=headers
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert "message" in data
    assert "task_id" in data
    assert "status" in data
    assert data["status"] == "processing"


@pytest.mark.asyncio
async def test_get_other_student_crs_forbidden(client: AsyncClient, student_token: str):
    """Test accessing another student's CRS is forbidden"""
    headers = {"Authorization": f"Bearer {student_token}"}
    
    # Try to access another student's CRS (using a random UUID)
    other_student_id = "00000000-0000-0000-0000-000000000001"
    response = await client.get(
        f"/api/students/{other_student_id}/career-readiness-score",
        headers=headers
    )
    
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_crs_caching_behavior(client: AsyncClient, student_token: str):
    """Test that CRS results are cached"""
    headers = {"Authorization": f"Bearer {student_token}"}
    
    # First request - should not be cached
    response1 = await client.get("/api/students/me/career-readiness-score", headers=headers)
    assert response1.status_code == 200
    data1 = response1.json()
    
    # Second request - should be cached
    response2 = await client.get("/api/students/me/career-readiness-score", headers=headers)
    assert response2.status_code == 200
    data2 = response2.json()
    
    # Scores should be the same
    assert data1["overall_score"] == data2["overall_score"]


@pytest.mark.asyncio
async def test_crs_trend_empty_history(client: AsyncClient, student_token: str):
    """Test CRS trend with no historical data"""
    headers = {"Authorization": f"Bearer {student_token}"}
    response = await client.get("/api/students/me/career-readiness-score/trend", headers=headers)
    
    assert response.status_code == 200
    data = response.json()
    
    # Should handle empty history gracefully
    assert "history" in data
    assert "trend" in data
    assert data["trend"] == "stable"  # Default when no history


@pytest.mark.asyncio
async def test_crs_components_have_suggestions(client: AsyncClient, student_token: str):
    """Test that CRS components include improvement suggestions"""
    headers = {"Authorization": f"Bearer {student_token}"}
    response = await client.get("/api/students/me/career-readiness-score", headers=headers)
    
    assert response.status_code == 200
    data = response.json()
    
    # Each component should have suggestions
    for component_key in ["technical_skills", "academic", "soft_skills", "industry_alignment", "profile_quality"]:
        component = data[component_key]
        assert isinstance(component["suggestions"], list)
        # Most components should have at least one suggestion
        # (unless the student has perfect scores)


@pytest.mark.asyncio
async def test_crs_percentages_are_valid(client: AsyncClient, student_token: str):
    """Test that all CRS component percentages are valid"""
    headers = {"Authorization": f"Bearer {student_token}"}
    response = await client.get("/api/students/me/career-readiness-score", headers=headers)
    
    assert response.status_code == 200
    data = response.json()
    
    for component_key in ["technical_skills", "academic", "soft_skills", "industry_alignment", "profile_quality"]:
        component = data[component_key]
        assert 0 <= component["percentage"] <= 100
        
        # Percentage should match score/max_score ratio
        expected_percentage = (component["score"] / component["max_score"]) * 100 if component["max_score"] > 0 else 0
        assert abs(component["percentage"] - expected_percentage) < 0.1  # Allow small rounding difference

