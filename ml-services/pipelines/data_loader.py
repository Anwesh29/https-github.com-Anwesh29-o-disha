"""
DataLoader for fetching student data from PostgreSQL for ML training.
"""

import asyncio
import pandas as pd
import logging
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import select
from sqlalchemy.orm import selectinload
import sys
import os

# Add parent directory to path for backend imports
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'backend'))

from models.student import Student
from models.student_skill import StudentSkill
from models.certification import Certification
from models.project import Project
from models.college import College
from models.career_path import CareerPath
from models.student_career_interest import StudentCareerInterest
from config import settings


logger = logging.getLogger(__name__)


class DataLoader:
    """Loads student data from PostgreSQL for ML training"""
    
    def __init__(self):
        self.engine = create_async_engine(settings.get_async_database_url())
        self.session_factory = async_sessionmaker(self.engine, expire_on_commit=False)
        self.logger = logging.getLogger(__name__)
    
    async def load_students_data(self, limit: int = None) -> pd.DataFrame:
        """
        Load student data with all relationships for ML training.
        
        Args:
            limit: Optional limit on number of students to load
            
        Returns:
            DataFrame with student features
        """
        async with self.session_factory() as session:
            # Query all students with relationships
            stmt = select(Student).options(
                selectinload(Student.skills),
                selectinload(Student.certifications),
                selectinload(Student.projects),
                selectinload(Student.college),
                selectinload(Student.crs_history)
            )
            
            if limit:
                stmt = stmt.limit(limit)
            
            result = await session.execute(stmt)
            students = result.scalars().all()
            
            # Convert to list of dicts with flattened features
            student_records = []
            for student in students:
                # Calculate skill metrics
                skill_count = len(student.skills)
                avg_skill_proficiency = sum(s.proficiency_level for s in student.skills) / skill_count if skill_count > 0 else 0
                verified_skill_count = sum(1 for s in student.skills if s.is_verified)
                skills_list = ",".join([s.skill_name for s in student.skills])
                
                # Get latest CRS
                latest_crs = student.crs_history[0] if student.crs_history else None
                
                record = {
                    'student_id': student.id,
                    'email': student.email,
                    'first_name': student.first_name,
                    'last_name': student.last_name,
                    'branch': student.branch,
                    'year': student.year,
                    'cgpa': student.cgpa or 0.0,
                    'college_name': student.college.name if student.college else '',
                    'college_city': student.college.city if student.college else '',
                    'skill_count': skill_count,
                    'avg_skill_proficiency': avg_skill_proficiency,
                    'verified_skill_count': verified_skill_count,
                    'skills_list': skills_list,
                    'certification_count': len(student.certifications),
                    'project_count': len(student.projects),
                    'has_github': bool(student.github_url),
                    'has_linkedin': bool(student.linkedin_url),
                    'has_resume': bool(student.resume_url),
                    'career_readiness_score': latest_crs.score if latest_crs else 0,
                    'profile_completeness': student.profile_completeness
                }
                student_records.append(record)
            
            self.logger.info(f"Loaded {len(student_records)} students from database")
            return pd.DataFrame(student_records)
    
    async def load_career_paths(self) -> pd.DataFrame:
        """
        Load active career paths from database.
        
        Returns:
            DataFrame with career path data
        """
        async with self.session_factory() as session:
            stmt = select(CareerPath).where(CareerPath.is_active == True)
            result = await session.execute(stmt)
            career_paths = result.scalars().all()
            
            records = []
            for cp in career_paths:
                records.append({
                    'career_path_id': cp.id,
                    'name': cp.name,
                    'category': cp.category,
                    'required_skills': cp.required_skills or [],
                    'preferred_skills': cp.preferred_skills or [],
                    'min_cgpa': cp.min_cgpa or 0,
                    'relevant_branches': cp.relevant_branches or [],
                    'avg_salary_min': cp.avg_salary_min,
                    'avg_salary_max': cp.avg_salary_max,
                    'job_count_estimate': cp.job_count_estimate,
                    'growth_rate': cp.growth_rate
                })
            
            self.logger.info(f"Loaded {len(records)} career paths from database")
            return pd.DataFrame(records)
    
    async def load_student_career_interactions(self) -> pd.DataFrame:
        """
        Load student-career interactions for collaborative filtering.
        
        Returns:
            DataFrame with columns: student_id, career_path_id, interest_level
        """
        async with self.session_factory() as session:
            stmt = select(StudentCareerInterest)
            result = await session.execute(stmt)
            interactions = result.scalars().all()
            
            records = []
            for interaction in interactions:
                records.append({
                    'student_id': interaction.student_id,
                    'career_path_id': interaction.career_path_id,
                    'interest_level': interaction.interest_level
                })
            
            self.logger.info(f"Loaded {len(records)} student-career interactions from database")
            return pd.DataFrame(records)
    
    async def load_placement_outcomes(self, placement_year: int = None) -> pd.DataFrame:
        """
        Load historical placement outcome data with student features for training predictive models.
        
        Args:
            placement_year: Optional filter for specific placement year
        
        Returns:
            DataFrame with placement outcomes and student features
        """
        from models.placement_outcome import PlacementOutcome
        from sqlalchemy.orm import selectinload
        
        async with self.session_factory() as session:
            # Query placement outcomes with eager-loaded student relationships
            query = select(PlacementOutcome).options(
                selectinload(PlacementOutcome.student).selectinload(Student.skills),
                selectinload(PlacementOutcome.student).selectinload(Student.certifications),
                selectinload(PlacementOutcome.student).selectinload(Student.projects),
                selectinload(PlacementOutcome.student).selectinload(Student.college)
            )
            
            # Filter by year if provided
            if placement_year is not None:
                query = query.where(PlacementOutcome.placement_year == placement_year)
            
            result = await session.execute(query)
            placements = result.scalars().all()
            
            records = []
            for placement in placements:
                student = placement.student
                
                # Calculate student features
                skill_count = len(student.skills) if student.skills else 0
                avg_skill_proficiency = (
                    sum(s.proficiency_level for s in student.skills) / skill_count
                    if skill_count > 0 else 0
                )
                certification_count = len(student.certifications) if student.certifications else 0
                project_count = len(student.projects) if student.projects else 0
                
                # Get college tier
                college_tier = student.college.subscription_tier if student.college else "basic"
                
                # Create record with both placement data and student features
                records.append({
                    # Placement outcome data
                    'placement_id': placement.id,
                    'student_id': placement.student_id,
                    'company_name': placement.company_name,
                    'job_title': placement.job_title,
                    'salary_lpa': placement.salary_lpa,
                    'placement_type': placement.placement_type,
                    'placed': placement.placed,
                    'placement_year': placement.placement_year,
                    'location': placement.location,
                    'is_core_branch': placement.is_core_branch,
                    
                    # Student features
                    'branch': student.branch,
                    'year': student.year,
                    'cgpa': student.cgpa if student.cgpa else 0,
                    'skill_count': skill_count,
                    'avg_skill_proficiency': avg_skill_proficiency,
                    'certification_count': certification_count,
                    'project_count': project_count,
                    'career_readiness_score': student.career_readiness_score if student.career_readiness_score else 0,
                    'college_tier': college_tier
                })
            
            self.logger.info(f"Loaded {len(records)} placement outcomes from database")
            return pd.DataFrame(records)

