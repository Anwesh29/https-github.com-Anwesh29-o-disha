"""
University Analytics Service

Aggregates college-level placement and student metrics for university administrators.
"""

from typing import Dict, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, case, and_
from sqlalchemy.orm import selectinload
import logging
from datetime import datetime

from models.student import Student
from models.placement_outcome import PlacementOutcome
from models.student_skill import StudentSkill
from models.job import Job
from models.job_skill import JobSkill
from models.application import Application

logger = logging.getLogger(__name__)


class UniversityAnalyticsService:
    """
    Service for calculating college-level analytics and metrics.
    
    Provides methods for:
    - Overview metrics (placement rate, average CTC, distributions)
    - Department-wise breakdowns
    - Skill gap analysis
    - Year-over-year trends
    - At-risk student identification
    """
    
    async def calculate_overview_metrics(
        self, college_id: str, db: AsyncSession
    ) -> Dict:
        """
        Calculate comprehensive college-level overview metrics.
        
        Args:
            college_id: UUID of the college
            db: Database session
            
        Returns:
            Dictionary with overview metrics including:
            - total_students, placement_rate, average_ctc, median_ctc, highest_ctc
            - crs_distribution, branch_distribution, year_distribution
        """
        try:
            # Query all students for college with relationships
            result = await db.execute(
                select(Student)
                .where(Student.college_id == college_id)
                .options(
                    selectinload(Student.placement_outcomes),
                    selectinload(Student.skills)
                )
            )
            students = result.scalars().all()
            
            if not students:
                return self._empty_overview_metrics()
            
            total_students = len(students)
            
            # Calculate placement metrics
            placed_students = []
            for student in students:
                for outcome in student.placement_outcomes:
                    if outcome.placed:
                        placed_students.append(outcome)
                        break
            
            placement_rate = (len(placed_students) / total_students * 100) if total_students > 0 else 0.0
            
            # Calculate CTC metrics
            ctc_values = [outcome.salary_lpa for outcome in placed_students if outcome.salary_lpa]
            average_ctc = sum(ctc_values) / len(ctc_values) if ctc_values else 0.0
            median_ctc = sorted(ctc_values)[len(ctc_values) // 2] if ctc_values else None
            highest_ctc = max(ctc_values) if ctc_values else None
            
            # CRS distribution
            crs_distribution = {
                "0-40": 0,
                "40-60": 0,
                "60-80": 0,
                "80-100": 0
            }
            for student in students:
                crs = student.career_readiness_score or 0
                if crs < 40:
                    crs_distribution["0-40"] += 1
                elif crs < 60:
                    crs_distribution["40-60"] += 1
                elif crs < 80:
                    crs_distribution["60-80"] += 1
                else:
                    crs_distribution["80-100"] += 1
            
            # Branch distribution
            branch_distribution = {}
            for student in students:
                branch = student.branch or "Unknown"
                branch_distribution[branch] = branch_distribution.get(branch, 0) + 1
            
            # Year distribution
            year_distribution = {}
            for student in students:
                year = str(student.year) if student.year else "Unknown"
                year_distribution[year] = year_distribution.get(year, 0) + 1
            
            return {
                "total_students": total_students,
                "placement_rate": round(placement_rate, 2),
                "average_ctc": round(average_ctc, 2),
                "median_ctc": round(median_ctc, 2) if median_ctc else None,
                "highest_ctc": round(highest_ctc, 2) if highest_ctc else None,
                "total_placements": len(placed_students),
                "crs_distribution": crs_distribution,
                "branch_distribution": branch_distribution,
                "year_distribution": year_distribution
            }
            
        except Exception as e:
            logger.error(f"Error calculating overview metrics for college {college_id}: {str(e)}")
            raise
    
    async def calculate_department_metrics(
        self, college_id: str, department: str, db: AsyncSession
    ) -> Dict:
        """
        Calculate department-specific metrics with comparison to college average.
        
        Args:
            college_id: UUID of the college
            department: Department/branch name
            db: Database session
            
        Returns:
            Dictionary with department metrics and comparison to college average
        """
        try:
            # Get department students
            result = await db.execute(
                select(Student)
                .where(and_(Student.college_id == college_id, Student.branch == department))
                .options(
                    selectinload(Student.placement_outcomes),
                    selectinload(Student.skills)
                )
            )
            dept_students = result.scalars().all()
            
            if not dept_students:
                return self._empty_department_metrics(department)
            
            # Calculate department metrics
            total_students = len(dept_students)
            
            placed_students = []
            for student in dept_students:
                for outcome in student.placement_outcomes:
                    if outcome.placed:
                        placed_students.append(outcome)
                        break
            
            placement_rate = (len(placed_students) / total_students * 100) if total_students > 0 else 0.0
            
            ctc_values = [outcome.salary_lpa for outcome in placed_students if outcome.salary_lpa]
            average_ctc = sum(ctc_values) / len(ctc_values) if ctc_values else 0.0
            
            crs_values = [s.career_readiness_score for s in dept_students if s.career_readiness_score]
            average_crs = sum(crs_values) / len(crs_values) if crs_values else 0.0
            
            # Top skills in department
            skill_counts = {}
            skill_proficiency = {}
            for student in dept_students:
                for skill in student.skills:
                    skill_name = skill.skill_name
                    skill_counts[skill_name] = skill_counts.get(skill_name, 0) + 1
                    if skill_name not in skill_proficiency:
                        skill_proficiency[skill_name] = []
                    skill_proficiency[skill_name].append(skill.proficiency_level or 50)
            
            top_skills = [
                {
                    "skill_name": skill,
                    "student_count": count,
                    "avg_proficiency": round(sum(skill_proficiency[skill]) / len(skill_proficiency[skill]))
                }
                for skill, count in sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)[:10]
            ]
            
            # Get college average for comparison
            college_metrics = await self.calculate_overview_metrics(college_id, db)
            
            comparison_to_college = {
                "placement_rate_diff": round(placement_rate - college_metrics["placement_rate"], 2),
                "ctc_diff": round(average_ctc - college_metrics["average_ctc"], 2),
                "crs_diff": round(average_crs - (college_metrics.get("average_crs", 0) or 0), 2)
            }
            
            return {
                "department_name": department,
                "total_students": total_students,
                "placement_rate": round(placement_rate, 2),
                "average_ctc": round(average_ctc, 2),
                "average_crs": round(average_crs, 2),
                "top_skills": top_skills,
                "skill_gaps": [],  # To be filled by skill gap analysis
                "comparison_to_college": comparison_to_college
            }
            
        except Exception as e:
            logger.error(f"Error calculating department metrics for {department}: {str(e)}")
            raise
    
    async def generate_skill_gap_heatmap(
        self, college_id: str, db: AsyncSession
    ) -> Dict:
        """
        Generate skill gap heatmap showing skills × departments matrix with job demand.
        
        Args:
            college_id: UUID of the college
            db: Database session
            
        Returns:
            Dictionary with heatmap data and critical gaps (considering both supply and demand)
        """
        try:
            # Get all students with skills
            result = await db.execute(
                select(Student)
                .where(Student.college_id == college_id)
                .options(selectinload(Student.skills))
            )
            students = result.scalars().all()
            
            # Get all active jobs with skills
            jobs_result = await db.execute(
                select(Job)
                .where(Job.status == 'active')
                .options(selectinload(Job.skills))
            )
            active_jobs = jobs_result.scalars().all()
            
            # Get all departments
            departments = list(set(s.branch for s in students if s.branch))
            
            # Get all skills from students
            all_skills = set()
            for student in students:
                for skill in student.skills:
                    all_skills.add(skill.skill_name)
            
            # Add skills from job requirements
            for job in active_jobs:
                for skill in job.skills:
                    all_skills.add(skill.skill_name)
            
            skills_list = sorted(list(all_skills))[:20]  # Limit to top 20 skills
            
            # Calculate job demand per skill (percentage of jobs requiring each skill)
            skill_demand = {}
            total_jobs = len(active_jobs) if active_jobs else 1
            for skill in skills_list:
                jobs_requiring_skill = sum(
                    1 for job in active_jobs 
                    if any(js.skill_name == skill for js in job.skills)
                )
                skill_demand[skill] = (jobs_requiring_skill / total_jobs * 100) if total_jobs > 0 else 0
            
            # Build heatmap matrix: departments × skills (student supply)
            heatmap_data = []
            for dept in departments:
                dept_students = [s for s in students if s.branch == dept]
                dept_row = []
                for skill in skills_list:
                    students_with_skill = sum(
                        1 for s in dept_students 
                        if any(sk.skill_name == skill for sk in s.skills)
                    )
                    percentage = (students_with_skill / len(dept_students) * 100) if dept_students else 0
                    dept_row.append(round(percentage, 1))
                heatmap_data.append(dept_row)
            
            # Identify critical gaps (high demand > 50%, low supply < 30%)
            critical_gaps = []
            for dept_idx, dept in enumerate(departments):
                dept_students_count = len([s for s in students if s.branch == dept])
                for skill_idx, skill in enumerate(skills_list):
                    supply_pct = heatmap_data[dept_idx][skill_idx]
                    demand_pct = skill_demand.get(skill, 0)
                    gap_score = demand_pct - supply_pct
                    
                    # Critical if demand > 50% and supply < 30%, or gap > 40%
                    if (demand_pct > 50 and supply_pct < 30) or gap_score > 40:
                        critical_gaps.append({
                            "department": dept,
                            "skill": skill,
                            "supply_percentage": round(supply_pct, 1),
                            "demand_percentage": round(demand_pct, 1),
                            "gap_percentage": round(gap_score, 1),
                            "students_affected": dept_students_count
                        })
            
            return {
                "departments": departments,
                "skills": skills_list,
                "heatmap_data": heatmap_data,
                "skill_demand": skill_demand,
                "critical_gaps": sorted(critical_gaps, key=lambda x: x["gap_percentage"], reverse=True)[:10]
            }
            
        except Exception as e:
            logger.error(f"Error generating skill gap heatmap: {str(e)}")
            raise
    
    async def identify_at_risk_students(
        self,
        college_id: str,
        prediction_service,
        db: AsyncSession,
        department: Optional[str] = None
    ) -> List[Dict]:
        """
        Identify at-risk students using ML placement predictor.
        
        Args:
            college_id: UUID of the college
            prediction_service: PredictionService instance
            db: Database session
            department: Optional filter by department
            
        Returns:
            List of at-risk students with risk levels and probabilities
        """
        try:
            # Query active students (year 3-4)
            query = select(Student).where(
                and_(
                    Student.college_id == college_id,
                    Student.year.in_([3, 4]),
                    Student.is_active == True
                )
            ).options(
                selectinload(Student.skills),
                selectinload(Student.certifications),
                selectinload(Student.projects),
                selectinload(Student.college)
            )
            
            if department:
                query = query.where(Student.branch == department)
            
            result = await db.execute(query)
            students = result.scalars().all()
            
            if not students:
                return []
            
            # Batch predict placement probabilities
            at_risk_students = []
            for student in students:
                try:
                    # Get prediction using existing prediction service
                    prediction = await prediction_service.predict_placement_probability(student, db)
                    probability = prediction.get("probability", 0.5)
                    
                    # Filter students with probability < 0.5
                    if probability < 0.5:
                        # Classify risk level
                        if probability < 0.3:
                            risk_level = "critical"
                        elif probability < 0.4:
                            risk_level = "high"
                        else:
                            risk_level = "medium"
                        
                        at_risk_students.append({
                            "student_id": str(student.id),
                            "name": f"{student.first_name} {student.last_name}",
                            "branch": student.branch,
                            "year": student.year,
                            "cgpa": student.cgpa or 0.0,
                            "career_readiness_score": student.career_readiness_score or 0.0,
                            "placement_probability": round(probability, 3),
                            "risk_level": risk_level,
                            "key_weaknesses": [],  # To be filled by intervention recommender
                            "recommended_interventions": []
                        })
                except Exception as e:
                    logger.warning(f"Failed to predict for student {student.id}: {str(e)}")
                    continue
            
            # Sort by probability ascending (most at-risk first)
            at_risk_students.sort(key=lambda x: x["placement_probability"])
            
            return at_risk_students
            
        except Exception as e:
            logger.error(f"Error identifying at-risk students: {str(e)}")
            raise
    
    async def calculate_year_over_year_trends(
        self, college_id: str, db: AsyncSession
    ) -> Dict:
        """
        Calculate year-over-year trends from historical placement data.
        
        Data Integrity Guarantee:
        - Each student has exactly ONE PlacementOutcome record per placement_year
        - This is enforced by unique constraint (student_id, placement_year)
        - All final-year students have a record with placed=False (updated to True upon placement)
        - Cohort size = COUNT(DISTINCT student_id) for that year (includes both placed and unplaced)
        - Placement rate = (placed students / cohort size) * 100 (accurate, no underestimation)
        
        Args:
            college_id: UUID of the college
            db: Database session
            
        Returns:
            Dictionary with yearly metrics and trends
        """
        try:
            # Get all placement outcomes grouped by year
            result = await db.execute(
                select(PlacementOutcome)
                .join(Student)
                .where(Student.college_id == college_id)
                .options(selectinload(PlacementOutcome.student))
            )
            placements = result.scalars().all()
            
            # Group placements by year
            yearly_placement_data = {}
            
            for placement in placements:
                year = placement.placement_year or datetime.now().year
                student_id = placement.student_id
                
                if year not in yearly_placement_data:
                    yearly_placement_data[year] = {"placed": [], "student_ids": set()}
                
                # Due to unique constraint (student_id, placement_year), each student appears once per year
                yearly_placement_data[year]["student_ids"].add(student_id)
                if placement.placed:
                    yearly_placement_data[year]["placed"].append(placement)
            
            # Calculate cohort sizes (total final-year students) per year
            # With the unique constraint, cohort_size = count of ALL placement records for that year
            # This includes both placed (placed=True) and unplaced (placed=False) students
            cohort_sizes = {}
            for year in yearly_placement_data.keys():
                # Count unique students from placement records as cohort (guaranteed accurate due to constraint)
                cohort_sizes[year] = len(yearly_placement_data[year]["student_ids"])
            
            # Calculate metrics per year
            yearly_metrics = []
            sorted_years = sorted(yearly_placement_data.keys())
            
            for idx, year in enumerate(sorted_years):
                data = yearly_placement_data[year]
                cohort_size = cohort_sizes.get(year, 0)
                
                placement_rate = (len(data["placed"]) / cohort_size * 100) if cohort_size > 0 else 0.0
                
                ctc_values = [p.salary_lpa for p in data["placed"] if p.salary_lpa]
                average_ctc = sum(ctc_values) / len(ctc_values) if ctc_values else 0.0
                
                change_from_previous = None
                if idx > 0:
                    prev_year = sorted_years[idx - 1]
                    prev_data = yearly_placement_data[prev_year]
                    prev_cohort_size = cohort_sizes.get(prev_year, 0)
                    prev_placement_rate = (len(prev_data["placed"]) / prev_cohort_size * 100) if prev_cohort_size > 0 else 0.0
                    prev_ctc_values = [p.salary_lpa for p in prev_data["placed"] if p.salary_lpa]
                    prev_average_ctc = sum(prev_ctc_values) / len(prev_ctc_values) if prev_ctc_values else 0.0
                    
                    change_from_previous = {
                        "placement_rate_change": round(placement_rate - prev_placement_rate, 2),
                        "ctc_change": round(average_ctc - prev_average_ctc, 2)
                    }
                
                yearly_metrics.append({
                    "year": year,
                    "placement_rate": round(placement_rate, 2),
                    "average_ctc": round(average_ctc, 2),
                    "total_placements": len(data["placed"]),
                    "total_students": cohort_size,
                    "change_from_previous": change_from_previous
                })
            
            return {
                "yearly_metrics": yearly_metrics,
                "trends": self._analyze_trends(yearly_metrics)
            }
            
        except Exception as e:
            logger.error(f"Error calculating year-over-year trends: {str(e)}")
            raise
    
    def _analyze_trends(self, yearly_metrics: List[Dict]) -> Dict:
        """Analyze trends from yearly metrics."""
        if len(yearly_metrics) < 2:
            return {"insights": ["Insufficient data for trend analysis"]}
        
        latest = yearly_metrics[-1]
        previous = yearly_metrics[-2]
        
        insights = []
        if latest["change_from_previous"]:
            rate_change = latest["change_from_previous"]["placement_rate_change"]
            if rate_change > 0:
                insights.append(f"Placement rate improved by {abs(rate_change)}%")
            elif rate_change < 0:
                insights.append(f"Placement rate declined by {abs(rate_change)}%")
            
            ctc_change = latest["change_from_previous"]["ctc_change"]
            if ctc_change > 0:
                insights.append(f"Average CTC increased by ₹{abs(ctc_change)} LPA")
            elif ctc_change < 0:
                insights.append(f"Average CTC decreased by ₹{abs(ctc_change)} LPA")
        
        return {
            "insights": insights,
            "latest_year": latest["year"],
            "latest_placement_rate": latest["placement_rate"],
            "latest_ctc": latest["average_ctc"]
        }
    
    def _empty_overview_metrics(self) -> Dict:
        """Return empty overview metrics structure."""
        return {
            "total_students": 0,
            "placement_rate": 0.0,
            "average_ctc": 0.0,
            "median_ctc": None,
            "highest_ctc": None,
            "total_placements": 0,
            "crs_distribution": {"0-40": 0, "40-60": 0, "60-80": 0, "80-100": 0},
            "branch_distribution": {},
            "year_distribution": {}
        }
    
    def _empty_department_metrics(self, department: str) -> Dict:
        """Return empty department metrics structure."""
        return {
            "department_name": department,
            "total_students": 0,
            "placement_rate": 0.0,
            "average_ctc": 0.0,
            "average_crs": 0.0,
            "top_skills": [],
            "skill_gaps": [],
            "comparison_to_college": {
                "placement_rate_diff": 0.0,
                "ctc_diff": 0.0,
                "crs_diff": 0.0
            }
        }

