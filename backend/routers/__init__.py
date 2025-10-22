"""
Routers package for API endpoint handlers.
"""

from routers.auth import router as auth_router
from routers.students import router as students_router
from routers.crs import router as crs_router
from routers.recommendations import router as recommendations_router
from routers.employers import router as employers_router
from routers.jobs import router as jobs_router
from routers.applications import router as applications_router
from routers.matching import router as matching_router
from routers.analytics import router as analytics_router
from routers.predictions import router as predictions_router
from routers.interview import router as interview_router
from routers.university_analytics import router as university_analytics_router
from routers.search import router as search_router
from routers.content import router as content_router
from routers.projects import router as projects_router
from routers.colleges import router as colleges_router

__all__ = ["auth_router", "students_router", "crs_router", "recommendations_router", "employers_router", "jobs_router", "applications_router", "matching_router", "analytics_router", "predictions_router", "interview_router", "university_analytics_router", "search_router", "content_router", "projects_router", "colleges_router"]

