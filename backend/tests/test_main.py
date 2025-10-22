from fastapi.testclient import TestClient
from main import app

# Create test client
client = TestClient(app)


def test_health_check():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    
    data = response.json()
    assert data["status"] == "healthy"
    assert "timestamp" in data


def test_root():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    
    data = response.json()
    assert "message" in data
    assert data["message"] == "Welcome to O-Disha API"
    assert data["version"] == "1.0.0"
    assert data["docs"] == "/api/docs"


def test_cors_headers():
    """Test CORS headers are properly set"""
    response = client.options(
        "/health",
        headers={"Origin": "http://localhost:3000"}
    )
    
    # Check that CORS headers are present
    assert "access-control-allow-origin" in response.headers or \
           "Access-Control-Allow-Origin" in response.headers

