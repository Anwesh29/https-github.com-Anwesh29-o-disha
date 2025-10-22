from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from datetime import datetime
import os
import socketio
import time
from typing import Callable
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
import logging

logger = logging.getLogger(__name__)

from database import init_db, close_db
from routers import auth_router, students_router, crs_router, recommendations_router, employers_router, jobs_router, applications_router, matching_router, analytics_router, predictions_router, interview_router, university_analytics_router, search_router, content_router, projects_router, colleges_router
from routers.gdpr import router as gdpr_router
from services.recommendation_service import RecommendationService
from services.prediction_service import PredictionService
from services.socket_service import SocketService
from services.vector_search_service import VectorSearchService
from services.matching_service import MatchingService
from middleware.rate_limit_middleware import RateLimitMiddleware
from middleware.csrf_middleware import CSRFProtectionMiddleware
from middleware.security_headers_middleware import SecurityHeadersMiddleware
from config import settings


# Initialize FastAPI app (will be wrapped with Socket.io)
fastapi_app = FastAPI(
    title="O-Disha API",
    version="1.0.0",
    description="AI-Powered Career Recommendation Platform API",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    lifespan=None  # Will be set after lifespan is defined
)

# Response time logging middleware
class ResponseTimeMiddleware(BaseHTTPMiddleware):
    """Middleware to track and log API response times"""
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start_time = time.time()
        response = await call_next(request)
        duration_ms = (time.time() - start_time) * 1000
        
        # Add response time header for debugging
        response.headers["X-Response-Time"] = f"{duration_ms:.2f}ms"
        
        # Log slow requests (>1 second)
        if duration_ms > 1000:
            logger.warning(
                f"Slow request: {request.method} {request.url.path} - {duration_ms:.2f}ms"
            )
        else:
            logger.info(
                f"{request.method} {request.url.path} - {duration_ms:.2f}ms"
            )
        
        return response

# Configure CORS middleware
cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")

fastapi_app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add gzip compression middleware (70-80% size reduction for JSON responses)
fastapi_app.add_middleware(GZipMiddleware, minimum_size=1000)

# Add security middlewares (order matters - LIFO execution)
# Middlewares execute in reverse order of registration (LIFO stack)
# Desired execution order: ResponseTime -> RateLimit -> CSRF -> SecurityHeaders -> Route
# So we add them in reverse:

# 1. Security headers middleware (adds headers to all responses) - executes last (innermost)
fastapi_app.add_middleware(SecurityHeadersMiddleware)

# 2. CSRF protection middleware (validates tokens before processing) - executes third
fastapi_app.add_middleware(CSRFProtectionMiddleware)

# 3. Rate limiting middleware (rejects excessive requests early) - executes second (outermost security middleware)
fastapi_app.add_middleware(RateLimitMiddleware)

# 4. Response time logging middleware - executes first (outermost layer, wraps all other middlewares)
fastapi_app.add_middleware(ResponseTimeMiddleware)

# Include routers
fastapi_app.include_router(auth_router)
fastapi_app.include_router(students_router)
fastapi_app.include_router(crs_router)
fastapi_app.include_router(recommendations_router)
fastapi_app.include_router(employers_router)
fastapi_app.include_router(jobs_router)
fastapi_app.include_router(applications_router)
fastapi_app.include_router(matching_router)
fastapi_app.include_router(analytics_router)
fastapi_app.include_router(predictions_router)
fastapi_app.include_router(interview_router)
fastapi_app.include_router(university_analytics_router)
fastapi_app.include_router(search_router)
fastapi_app.include_router(content_router)
fastapi_app.include_router(projects_router)
fastapi_app.include_router(colleges_router)
fastapi_app.include_router(gdpr_router)

# Initialize Socket.io service at module level
# This allows us to wrap the FastAPI app with Socket.io before startup
socket_service = SocketService()


# Lifespan context manager for startup and shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage application lifespan: startup and shutdown events.
    Note: 'app' here is the FastAPI app, not the wrapped Socket.io app.
    """
    # Startup
    print("Starting O-Disha API...")
    print(f"Environment: {os.getenv('ENVIRONMENT', 'development')}")
    await init_db()
    print("Database initialized")
    
    # Load recommendation model
    print("Loading recommendation model...")
    recommendation_service = RecommendationService()
    model_loaded = await recommendation_service.load_model()
    if model_loaded:
        print("Recommendation model loaded successfully")
        fastapi_app.state.recommendation_service = recommendation_service
    else:
        print("Warning: Recommendation model not available - recommendations will be limited")
    
    # Load prediction models
    print("Loading prediction models...")
    prediction_service = PredictionService()
    prediction_models = await prediction_service.load_all_models()
    if prediction_models.get('salary_model'):
        print("[OK] Salary model loaded successfully")
    else:
        print("[WARNING] Salary model not available")
    if prediction_models.get('placement_model'):
        print("[OK] Placement model loaded successfully")
    else:
        print("[WARNING] Placement model not available")
    fastapi_app.state.prediction_service = prediction_service
    
    # Initialize vector search service for semantic search
    print("Initializing vector search service...")
    try:
        vector_search_service = VectorSearchService()
        if vector_search_service.client:
            print("[OK] Weaviate connection established")
            print("[OK] Vector search service ready for semantic matching")
            fastapi_app.state.vector_search_service = vector_search_service
            
            # Initialize matching service with vector search integration
            matching_service = MatchingService(vector_search_service=vector_search_service)
            fastapi_app.state.matching_service = matching_service
            print("[OK] Matching service enhanced with semantic similarity")
        else:
            print("[WARNING] Weaviate not available - semantic search disabled")
            # Initialize matching service without vector search
            matching_service = MatchingService()
            fastapi_app.state.matching_service = matching_service
            print("[WARNING] Matching service running without semantic similarity")
    except Exception as e:
        print(f"[WARNING] Vector search service initialization failed: {e}")
        print("[WARNING] Semantic search will be unavailable")
        # Initialize matching service without vector search
        matching_service = MatchingService()
        fastapi_app.state.matching_service = matching_service
    
    # Initialize Socket.io service (already created at module level)
    print("Initializing Socket.io service...")
    await socket_service.initialize()
    # Store socket_service in app.state for router access
    fastapi_app.state.socket_service = socket_service
    print("Socket.io server initialized and ready to accept connections")
    
    yield
    
    # Shutdown
    print("Shutting down O-Disha API...")
    await close_db()
    print("Database connections closed")


# Set lifespan on FastAPI app
fastapi_app.router.lifespan_context = lifespan

# Health check endpoint
@fastapi_app.get("/health")
async def health_check():
    """Health check endpoint to verify API is running"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }

# Root endpoint
@fastapi_app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Welcome to O-Disha API",
        "version": "1.0.0",
        "docs": "/api/docs",
        "redoc": "/api/redoc",
        "auth_endpoints": {
            "register_student": "/api/auth/register/student",
            "register_employer": "/api/auth/register/employer",
            "register_university_admin": "/api/auth/register/university-admin",
            "login": "/api/auth/login",
            "refresh": "/api/auth/refresh",
            "me": "/api/auth/me"
        },
        "student_endpoints": {
            "student_profile": "/api/students/me/profile",
            "student_profile_by_id": "/api/students/{id}/profile",
            "student_skills": "/api/students/me/skills",
            "student_certifications": "/api/students/me/certifications",
            "student_projects": "/api/students/me/projects",
            "student_resume": "/api/students/me/resume",
            "career_readiness_score": "/api/students/me/career-readiness-score",
            "crs_trend": "/api/students/me/career-readiness-score/trend",
            "crs_recalculate": "/api/students/me/career-readiness-score/recalculate"
        },
        "recommendation_endpoints": {
            "career_recommendations": "/api/recommendations/career-paths",
            "skill_gaps": "/api/recommendations/skill-gaps",
            "learning_roadmap": "/api/recommendations/learning-roadmap"
        },
        "employer_endpoints": {
            "employer_profile": "/api/employers/me/profile",
            "employer_jobs": "/api/employers/me/jobs",
            "upload_logo": "/api/employers/me/logo"
        },
        "job_endpoints": {
            "jobs_list": "/api/jobs",
            "job_detail": "/api/jobs/{job_id}",
            "create_job": "/api/jobs",
            "update_job": "/api/jobs/{job_id}",
            "delete_job": "/api/jobs/{job_id}",
            "job_applications": "/api/jobs/{job_id}/applications"
        },
        "application_endpoints": {
            "my_applications": "/api/applications/me",
            "apply_to_job": "/api/applications",
            "generate_cover_letter": "/api/applications/generate-cover-letter"
        },
        "matching_endpoints": {
            "student_job_matches": "/api/matching/student-jobs",
            "job_candidate_matches": "/api/matching/job-candidates",
            "explain_match": "/api/matching/explain"
        },
        "analytics_endpoints": {
            "job_funnel_analytics": "/api/analytics/jobs/{job_id}/funnel",
            "application_timeline": "/api/analytics/applications/{application_id}/timeline",
            "employer_analytics": "/api/analytics/employer/overview"
        },
        "prediction_endpoints": {
            "salary_prediction": "/api/predictions/salary",
            "placement_probability": "/api/predictions/placement-probability",
            "salary_what_if": "/api/predictions/salary/what-if"
        },
        "interview_endpoints": {
            "start_interview": "/api/interview-bot/start-session",
            "process_response": "/api/interview-bot/process-response",
            "session_feedback": "/api/interview-bot/session/{id}/feedback",
            "interview_history": "/api/interview-bot/sessions/history"
        },
        "university_analytics_endpoints": {
            "university_overview": "/api/universities/me/analytics/overview",
            "university_overview_by_id": "/api/universities/{id}/analytics/overview",
            "department_analytics": "/api/universities/me/analytics/department/{dept}",
            "department_analytics_by_id": "/api/universities/{id}/analytics/department/{dept}",
            "at_risk_students": "/api/universities/me/analytics/at-risk-students",
            "generate_report": "/api/universities/me/reports/generate"
        },
        "semantic_search_endpoints": {
            "semantic_search": "/api/search/semantic",
            "index_status": "/api/search/index-status",
            "reindex": "/api/search/reindex"
        },
        "content_endpoints": {
            "content_feed": "/api/content/feed",
            "content_engage": "/api/content/{id}/engage",
            "content_detail": "/api/content/{id}",
            "content_create": "/api/content",
            "content_update": "/api/content/{id}",
            "content_delete": "/api/content/{id}"
        },
        "project_endpoints": {
            "project_suggestions": "/api/projects/suggestions",
            "project_templates": "/api/projects/templates",
            "project_template_detail": "/api/projects/templates/{id}",
            "project_collaboration": "/api/projects/collaborate",
            "collaboration_request": "/api/projects/{id}/collaboration-request",
            "collaboration_requests": "/api/projects/collaboration-requests",
            "update_collaboration_status": "/api/projects/collaboration-requests/{id}/status",
            "similar_projects": "/api/projects/{id}/similar",
            "github_sync": "/api/students/me/github/sync"
        },
        "gdpr_endpoints": {
            "data_export": "/api/gdpr/export",
            "delete_account": "/api/gdpr/delete-account",
            "data_summary": "/api/gdpr/data-summary"
        }
    }

# Wrap FastAPI app with Socket.io ASGI middleware
# This exposes Socket.io at /socket.io path and forwards all other requests to FastAPI
# The Socket.io AsyncServer is configured with CORS origins from settings.SOCKETIO_CORS_ORIGINS
socket_app = socketio.ASGIApp(
    socketio_server=socket_service.sio,
    other_asgi_app=fastapi_app,
    socketio_path='/socket.io'
)

# Export the wrapped ASGI application for ASGI servers (uvicorn, gunicorn)
# All /socket.io/* requests will be handled by Socket.io
# All other requests will be forwarded to FastAPI
app = socket_app
