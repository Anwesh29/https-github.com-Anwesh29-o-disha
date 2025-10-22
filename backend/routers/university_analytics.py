"""
University Analytics Router

Endpoints for university-level placement analytics and reporting.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from io import BytesIO
import logging
from typing import List, Optional

from database import get_db
from core.deps import get_current_university_admin
from models import UniversityAdmin, College, Student
from schemas.university import (
    UniversityOverviewResponse,
    DepartmentAnalyticsResponse,
    OverviewMetrics,
    DepartmentMetrics,
    SkillGapHeatmap,
    AtRiskStudent,
    InterventionRecommendation,
    YearOverYearTrend,
    ReportExportRequest,
)
from services.university_analytics_service import UniversityAnalyticsService
from services.intervention_recommender import InterventionRecommender
from services.report_generator import ReportGenerator
from services.redis_client import RedisClient

router = APIRouter(prefix="/api/universities", tags=["University Analytics"])
logger = logging.getLogger(__name__)

# Initialize services
analytics_service = UniversityAnalyticsService()
intervention_recommender = InterventionRecommender()
report_generator = ReportGenerator()
redis_client = RedisClient()


@router.get("/me/analytics/overview", response_model=UniversityOverviewResponse)
async def get_university_overview(
    request: Request,
    current_admin: UniversityAdmin = Depends(get_current_university_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Get comprehensive college-level analytics overview.
    
    Returns:
        - Placement rate, average CTC, student distributions
        - Skill gap heatmap
        - At-risk student count
        - Year-over-year trends
    
    Caching: 24-hour TTL in Redis
    """
    try:
        from sqlalchemy import select, func
        
        college_id = str(current_admin.college_id)
        cache_key = f"university:analytics:overview:{college_id}"
        
        # Check Redis cache
        cached_data = await redis_client.get(cache_key)
        if cached_data:
            logger.info(f"Returning cached overview for college {college_id}")
            return UniversityOverviewResponse(**cached_data, cached=True)
        
        # Check if college has any students
        result = await db.execute(
            select(func.count(Student.id)).where(Student.college_id == college_id)
        )
        student_count = result.scalar() or 0
        
        # Return empty data for colleges with no students
        if student_count == 0:
            logger.info(f"College {college_id} has no students, returning empty metrics")
            from models.college import College
            result = await db.execute(select(College).where(College.id == college_id))
            college = result.scalar_one_or_none()
            college_name = college.name if college else "Unknown College"
            
            return UniversityOverviewResponse(
                college_id=college_id,
                college_name=college_name,
                metrics=OverviewMetrics(
                    total_students=0,
                    placement_rate=0.0,
                    average_ctc=0.0,
                    median_ctc=0.0,
                    highest_ctc=0.0,
                    total_placements=0,
                    branch_distribution={},
                    year_distribution={},
                    crs_distribution={"0-40": 0, "40-60": 0, "60-80": 0, "80-100": 0}
                ),
                skill_gaps=SkillGapHeatmap(departments=[], skills=[], heatmap_data=[], critical_gaps=[]),
                at_risk_count=0,
                trends=[],
                generated_at=datetime.now().isoformat(),
                cached=False
            )
        
        # Calculate metrics for colleges with students
        logger.info(f"Calculating overview metrics for college {college_id}")
        
        metrics = await analytics_service.calculate_overview_metrics(college_id, db)
        skill_gaps = await analytics_service.generate_skill_gap_heatmap(college_id, db)
        trends = await analytics_service.calculate_year_over_year_trends(college_id, db)
        
        # Get at-risk count using shared prediction service
        prediction_service = request.app.state.prediction_service
        at_risk_students = await analytics_service.identify_at_risk_students(
            college_id, prediction_service, db
        )
        
        # Build response
        college_name = current_admin.college.name if current_admin.college else "Unknown College"
        response = UniversityOverviewResponse(
            college_id=college_id,
            college_name=college_name,
            metrics=OverviewMetrics(**metrics),
            skill_gaps=SkillGapHeatmap(**skill_gaps),
            at_risk_count=len(at_risk_students),
            trends=[YearOverYearTrend(**trend) for trend in trends.get("yearly_metrics", [])],
            generated_at=datetime.now().isoformat(),
            cached=False
        )
        
        # Cache for 24 hours
        await redis_client.set(cache_key, response.dict(), ttl=86400)
        
        return response
        
    except Exception as e:
        logger.error(f"Error calculating university overview: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to calculate analytics: {str(e)}"
        )


@router.get("/me/analytics/skill-gaps")
async def get_skill_gaps(
    current_admin: UniversityAdmin = Depends(get_current_university_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Get skill gap heatmap data for the college.
    
    Returns skill gaps across departments for visualization.
    """
    try:
        from sqlalchemy import select, func
        
        college_id = str(current_admin.college_id)
        
        # Check if college has any students
        result = await db.execute(
            select(func.count(Student.id)).where(Student.college_id == college_id)
        )
        student_count = result.scalar() or 0
        
        # Return empty data for colleges with no students
        if student_count == 0:
            return {
                "branches": [],
                "skills": [],
                "heatmap_data": []
            }
        
        # Get skill gaps for colleges with students
        skill_gaps = await analytics_service.generate_skill_gap_heatmap(college_id, db)
        return skill_gaps
        
    except Exception as e:
        logger.error(f"Error getting skill gaps: {str(e)}")
        # Return empty data instead of error
        return {
            "branches": [],
            "skills": [],
            "heatmap_data": []
        }


@router.get("/me/analytics/department/{department}", response_model=DepartmentAnalyticsResponse)
async def get_department_analytics(
    department: str,
    request: Request,
    current_admin: UniversityAdmin = Depends(get_current_university_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Get department-specific analytics with at-risk students and interventions.
    
    Args:
        department: Department/branch name (e.g., "CSE", "ECE")
    
    Returns:
        - Department metrics with comparison to college average
        - List of at-risk students in department
        - Recommended interventions
    
    Caching: 24-hour TTL in Redis
    """
    try:
        college_id = str(current_admin.college_id)
        cache_key = f"university:analytics:dept:{college_id}:{department}"
        
        # Check Redis cache
        cached_data = await redis_client.get(cache_key)
        if cached_data:
            logger.info(f"Returning cached department analytics for {department}")
            return DepartmentAnalyticsResponse(**cached_data, cached=True)
        
        # Calculate department metrics
        logger.info(f"Calculating department metrics for {department}")
        
        dept_metrics = await analytics_service.calculate_department_metrics(
            college_id, department, db
        )
        
        # Get at-risk students for department using shared prediction service
        prediction_service = request.app.state.prediction_service
        at_risk_students = await analytics_service.identify_at_risk_students(
            college_id, prediction_service, db, department=department
        )
        
        # Generate interventions for at-risk students
        interventions_list = []
        for student_data in at_risk_students:
            # Add interventions to student data
            student_obj = await db.get(Student, student_data["student_id"])
            if student_obj:
                intervention_data = intervention_recommender.recommend_interventions(
                    student_obj,
                    student_data["placement_probability"],
                    skill_gaps=dept_metrics.get("skill_gaps", [])
                )
                student_data["key_weaknesses"] = intervention_data["key_weaknesses"]
                student_data["recommended_interventions"] = [
                    i["title"] for i in intervention_data["interventions"][:3]
                ]
                
                # Collect interventions for aggregation
                interventions_list.extend(intervention_data["interventions"])
        
        # Aggregate interventions by type
        intervention_counts = {}
        for intervention in interventions_list:
            title = intervention["title"]
            if title not in intervention_counts:
                intervention_counts[title] = {
                    **intervention,
                    "target_students": 0
                }
            intervention_counts[title]["target_students"] += 1
        
        # Convert to list and add priority
        aggregated_interventions = []
        for intervention in intervention_counts.values():
            student_count = intervention["target_students"]
            intervention["priority"] = "critical" if student_count > 20 else "high" if student_count > 10 else "medium"
            aggregated_interventions.append(intervention)
        
        # Sort by target students (descending)
        aggregated_interventions.sort(key=lambda x: x["target_students"], reverse=True)
        
        # Build response
        response = DepartmentAnalyticsResponse(
            college_id=college_id,
            department=department,
            metrics=DepartmentMetrics(**dept_metrics),
            at_risk_students=[AtRiskStudent(**s) for s in at_risk_students],
            interventions=[InterventionRecommendation(**i) for i in aggregated_interventions[:10]],
            generated_at=datetime.now().isoformat(),
            cached=False
        )
        
        # Cache for 24 hours
        await redis_client.set(cache_key, response.dict(), ttl=86400)
        
        return response
        
    except Exception as e:
        logger.error(f"Error calculating department analytics: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to calculate department analytics: {str(e)}"
        )


@router.get("/me/analytics/at-risk-students", response_model=List[AtRiskStudent])
async def get_at_risk_students(
    request: Request,
    department: Optional[str] = None,
    risk_level: Optional[str] = None,
    current_admin: UniversityAdmin = Depends(get_current_university_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Get detailed list of at-risk students with personalized interventions.
    
    Query Parameters:
        - department: Filter by department (optional)
        - risk_level: Filter by risk level: critical, high, medium (optional)
    
    Returns:
        List of at-risk students with risk levels and recommended interventions
    
    Caching: 1-hour TTL (more dynamic than overview)
    """
    try:
        college_id = str(current_admin.college_id)
        cache_key = f"university:analytics:at_risk:{college_id}:{department or 'all'}:{risk_level or 'all'}"
        
        # Check Redis cache
        cached_data = await redis_client.get(cache_key)
        if cached_data:
            logger.info(f"Returning cached at-risk students")
            return [AtRiskStudent(**s) for s in cached_data]
        
        # Get at-risk students using shared prediction service
        logger.info(f"Identifying at-risk students for college {college_id}")
        
        prediction_service = request.app.state.prediction_service
        at_risk_students = await analytics_service.identify_at_risk_students(
            college_id, prediction_service, db, department=department
        )
        
        # Filter by risk level if specified
        if risk_level:
            at_risk_students = [s for s in at_risk_students if s["risk_level"] == risk_level]
        
        # Add detailed interventions for each student
        for student_data in at_risk_students:
            student_obj = await db.get(Student, student_data["student_id"])
            if student_obj:
                intervention_data = intervention_recommender.recommend_interventions(
                    student_obj,
                    student_data["placement_probability"]
                )
                student_data["key_weaknesses"] = intervention_data["key_weaknesses"]
                student_data["recommended_interventions"] = [
                    i["title"] for i in intervention_data["interventions"][:5]
                ]
        
        # Cache for 1 hour
        await redis_client.set(cache_key, at_risk_students, ttl=3600)
        
        return [AtRiskStudent(**s) for s in at_risk_students]
        
    except Exception as e:
        logger.error(f"Error getting at-risk students: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get at-risk students: {str(e)}"
        )


@router.get("/{college_id}/analytics/overview", response_model=UniversityOverviewResponse)
async def get_university_overview_by_id(
    college_id: str,
    current_admin: UniversityAdmin = Depends(get_current_university_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Get comprehensive college-level analytics overview by college ID.
    Validates that the authenticated admin belongs to the specified college.
    """
    # Validate that admin belongs to this college
    if str(current_admin.college_id) != college_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. You can only view analytics for your own college."
        )
    
    # Reuse the existing logic
    return await get_university_overview(current_admin, db)


@router.get("/{college_id}/analytics/department/{department}", response_model=DepartmentAnalyticsResponse)
async def get_department_analytics_by_id(
    college_id: str,
    department: str,
    current_admin: UniversityAdmin = Depends(get_current_university_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Get department-specific analytics by college ID and department.
    Validates that the authenticated admin belongs to the specified college.
    """
    # Validate that admin belongs to this college
    if str(current_admin.college_id) != college_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. You can only view analytics for your own college."
        )
    
    # Reuse the existing logic
    return await get_department_analytics(department, current_admin, db)


@router.post("/me/reports/generate")
async def generate_report(
    request: Request,
    report_request: ReportExportRequest,
    current_admin: UniversityAdmin = Depends(get_current_university_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Generate downloadable PDF or Excel report.
    
    Request Body:
        - report_type: overview, department, at_risk, trends
        - format: pdf, excel
        - department: Required for department reports
        - include_student_list: Include detailed student list
    
    Returns:
        File download with appropriate content-type
    """
    try:
        college_id = str(current_admin.college_id)
        college_name = current_admin.college.name
        
        logger.info(f"Generating {report_request.format} report: {report_request.report_type} for {college_name}")
        
        # Generate report based on type and format
        if report_request.report_type == "overview":
            # Get overview data
            metrics = await analytics_service.calculate_overview_metrics(college_id, db)
            
            if report_request.format == "pdf":
                pdf_bytes = await report_generator.generate_overview_report_pdf(
                    college_name, metrics
                )
                
                # Return as file download
                return Response(
                    content=pdf_bytes,
                    media_type="application/pdf",
                    headers={
                        "Content-Disposition": f"attachment; filename={college_name}_Overview_{datetime.now().strftime('%Y%m%d')}.pdf"
                    }
                )
            else:  # excel
                excel_bytes = await report_generator.generate_overview_report_excel(
                    college_name, metrics
                )
                
                return Response(
                    content=excel_bytes,
                    media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    headers={
                        "Content-Disposition": f"attachment; filename={college_name}_Overview_{datetime.now().strftime('%Y%m%d')}.xlsx"
                    }
                )
        
        elif report_request.report_type == "at_risk":
            # Get at-risk students using shared prediction service
            prediction_service = request.app.state.prediction_service
            if prediction_service is None:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="Prediction service unavailable"
                )
            at_risk_students = await analytics_service.identify_at_risk_students(
                college_id, prediction_service, db
            )
            
            # Generate interventions
            interventions = intervention_recommender.generate_workshop_recommendations(
                skill_gaps=[],
                student_count=len(at_risk_students)
            )
            
            if report_request.format == "pdf":
                pdf_bytes = await report_generator.generate_at_risk_report_pdf(
                    college_name,
                    at_risk_students,
                    {"interventions": interventions}
                )
                
                return Response(
                    content=pdf_bytes,
                    media_type="application/pdf",
                    headers={
                        "Content-Disposition": f"attachment; filename={college_name}_AtRisk_{datetime.now().strftime('%Y%m%d')}.pdf"
                    }
                )
        
        elif report_request.report_type == "department":
            if not report_request.department:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Department name required for department reports"
                )
            
            dept_metrics = await analytics_service.calculate_department_metrics(
                college_id, report_request.department, db
            )
            
            if report_request.format == "pdf":
                pdf_bytes = await report_generator.generate_department_report_pdf(
                    college_name, report_request.department, dept_metrics
                )
                
                return Response(
                    content=pdf_bytes,
                    media_type="application/pdf",
                    headers={
                        "Content-Disposition": f"attachment; filename={college_name}_{report_request.department}_{datetime.now().strftime('%Y%m%d')}.pdf"
                    }
                )
        
        elif report_request.report_type == "trends":
            trends = await analytics_service.calculate_year_over_year_trends(college_id, db)
            
            if report_request.format == "pdf":
                pdf_bytes = await report_generator.generate_trends_report_pdf(
                    college_name, trends
                )
                
                return Response(
                    content=pdf_bytes,
                    media_type="application/pdf",
                    headers={
                        "Content-Disposition": f"attachment; filename={college_name}_Trends_{datetime.now().strftime('%Y%m%d')}.pdf"
                    }
                )
        
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid report type: {report_request.report_type}"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating report: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate report: {str(e)}"
        )

