"""
Script to seed synthetic historical placement data for training predictive models.

Generates realistic placement records with correlations between:
- Student profiles (CRS, CGPA, skills, branch, college tier)
- Placement outcomes (salary, placement status)
"""

import asyncio
import sys
import os
import random
import numpy as np
from datetime import datetime

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'backend'))

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from models.student import Student
from models.placement_outcome import PlacementOutcome
from models.college import College
from config import settings
import logging


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Company pools by tier
TOP_COMPANIES = [
    "Google", "Microsoft", "Amazon", "Adobe", "Oracle", "Qualcomm",
    "Samsung", "Intel", "NVIDIA", "Cisco"
]

MID_TIER_COMPANIES = [
    "Accenture", "Cognizant", "Capgemini", "DXC Technology",
    "Tech Mahindra", "HCL Technologies", "L&T Infotech"
]

SERVICE_COMPANIES = [
    "TCS", "Infosys", "Wipro", "Mphasis", "Mindtree",
    "Persistent Systems", "Hexaware"
]

LOCAL_COMPANIES = [
    "Odisha Software Solutions", "Bhubaneswar Tech", "Smart Odisha",
    "Digital Odisha", "Odisha Innovations"
]

# Job titles by branch
JOB_TITLES = {
    "CSE": ["Software Engineer", "Full Stack Developer", "Backend Developer", "Frontend Developer", "DevOps Engineer"],
    "IT": ["Software Developer", "Systems Engineer", "IT Analyst", "Application Developer", "Software Trainee"],
    "ECE": ["Embedded Systems Engineer", "VLSI Engineer", "Hardware Engineer", "Signal Processing Engineer", "Network Engineer"],
    "Mechanical": ["Mechanical Engineer", "Design Engineer", "Production Engineer", "Quality Engineer", "Maintenance Engineer"],
    "Civil": ["Civil Engineer", "Structural Engineer", "Site Engineer", "Construction Engineer", "Project Engineer"],
    "Electrical": ["Electrical Engineer", "Power Systems Engineer", "Control Systems Engineer", "Automation Engineer"],
    "Other": ["Graduate Engineer Trainee", "Technical Associate", "Engineering Trainee", "Junior Engineer"]
}


def calculate_placement_probability(student, college_tier):
    """
    Calculate placement probability based on student profile.
    Returns probability between 0 and 1.
    """
    base_prob = 0.5
    
    # CRS contribution (0-40% boost)
    if student.career_readiness_score:
        crs = student.career_readiness_score
        if crs >= 85:
            base_prob += 0.35
        elif crs >= 75:
            base_prob += 0.25
        elif crs >= 65:
            base_prob += 0.15
        elif crs >= 50:
            base_prob += 0.05
        else:
            base_prob -= 0.10
    
    # CGPA contribution (0-20% boost)
    if student.cgpa:
        if student.cgpa >= 8.0:
            base_prob += 0.20
        elif student.cgpa >= 7.5:
            base_prob += 0.15
        elif student.cgpa >= 7.0:
            base_prob += 0.10
        elif student.cgpa >= 6.5:
            base_prob += 0.05
        else:
            base_prob -= 0.05
    
    # Skills contribution (0-15% boost)
    skill_count = len(student.skills) if student.skills else 0
    if skill_count >= 10:
        base_prob += 0.15
    elif skill_count >= 7:
        base_prob += 0.10
    elif skill_count >= 5:
        base_prob += 0.05
    elif skill_count < 3:
        base_prob -= 0.05
    
    # Branch contribution
    if student.branch in ["CSE", "IT"]:
        base_prob += 0.10
    elif student.branch in ["ECE", "Electrical"]:
        base_prob += 0.05
    elif student.branch in ["Mechanical", "Civil"]:
        base_prob -= 0.05
    
    # College tier contribution
    if college_tier in ["professional", "enterprise"]:
        base_prob += 0.10
    else:
        base_prob -= 0.05
    
    # Certification contribution
    cert_count = len(student.certifications) if student.certifications else 0
    base_prob += min(cert_count * 0.03, 0.10)
    
    # Project contribution
    project_count = len(student.projects) if student.projects else 0
    base_prob += min(project_count * 0.02, 0.08)
    
    # Ensure probability is between 0 and 1
    return max(0.05, min(0.95, base_prob))


def generate_salary(student, college_tier):
    """
    Generate realistic salary based on student profile and college tier.
    Returns salary in LPA.
    """
    # Base salary by branch and tier
    salary_ranges = {
        ("CSE", "enterprise"): (5.0, 12.0),
        ("CSE", "professional"): (4.0, 10.0),
        ("CSE", "basic"): (3.0, 8.0),
        ("IT", "enterprise"): (4.5, 11.0),
        ("IT", "professional"): (3.5, 9.0),
        ("IT", "basic"): (3.0, 7.5),
        ("ECE", "enterprise"): (4.0, 10.0),
        ("ECE", "professional"): (3.5, 8.0),
        ("ECE", "basic"): (3.0, 7.0),
        ("Mechanical", "enterprise"): (3.5, 8.0),
        ("Mechanical", "professional"): (3.0, 6.5),
        ("Mechanical", "basic"): (2.5, 6.0),
        ("Civil", "enterprise"): (3.5, 8.0),
        ("Civil", "professional"): (3.0, 6.5),
        ("Civil", "basic"): (2.5, 6.0),
    }
    
    # Get base range
    key = (student.branch, college_tier)
    if key not in salary_ranges:
        # Default for other branches
        salary_ranges[key] = (3.0, 7.0) if college_tier in ["professional", "enterprise"] else (2.5, 5.5)
    
    min_sal, max_sal = salary_ranges[key]
    base_salary = random.uniform(min_sal, max_sal)
    
    # Adjust based on CGPA (±0.3 LPA per CGPA point above/below 7)
    if student.cgpa:
        cgpa_adjustment = (student.cgpa - 7.0) * 0.3
        base_salary += cgpa_adjustment
    
    # Adjust based on skills (±0.1 LPA per 5 skills difference from mean)
    skill_count = len(student.skills) if student.skills else 0
    skill_adjustment = ((skill_count - 5) / 5) * 0.1
    base_salary += skill_adjustment
    
    # Adjust based on certifications (+0.2 LPA per cert)
    cert_count = len(student.certifications) if student.certifications else 0
    base_salary += cert_count * 0.2
    
    # Adjust based on projects (+0.15 LPA per project)
    project_count = len(student.projects) if student.projects else 0
    base_salary += project_count * 0.15
    
    # Adjust based on CRS (high correlation)
    if student.career_readiness_score:
        crs = student.career_readiness_score
        if crs >= 85:
            base_salary *= 1.3
        elif crs >= 75:
            base_salary *= 1.2
        elif crs >= 65:
            base_salary *= 1.1
        elif crs < 50:
            base_salary *= 0.9
    
    # Add random noise (±10-15%)
    noise = random.uniform(-0.15, 0.15)
    base_salary *= (1 + noise)
    
    # Ensure realistic bounds
    return max(2.5, min(15.0, base_salary))


def select_company_and_title(student, salary, college_tier):
    """
    Select company and job title based on salary and profile.
    """
    # Select company based on salary
    if salary >= 8.0:
        company = random.choice(TOP_COMPANIES)
    elif salary >= 5.0:
        if random.random() < 0.3:
            company = random.choice(TOP_COMPANIES)
        else:
            company = random.choice(MID_TIER_COMPANIES)
    elif salary >= 3.5:
        company = random.choice(MID_TIER_COMPANIES + SERVICE_COMPANIES)
    else:
        company = random.choice(SERVICE_COMPANIES + LOCAL_COMPANIES)
    
    # Select job title based on branch
    branch = student.branch if student.branch in JOB_TITLES else "Other"
    job_title = random.choice(JOB_TITLES[branch])
    
    return company, job_title


async def seed_placement_data():
    """
    Seed placement outcome data for all students.
    """
    logger.info("Starting placement data seeding...")
    
    # Create async engine and session
    engine = create_async_engine(settings.DATABASE_URL)
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        # Load all students with relationships
        result = await session.execute(
            select(Student).options(
                selectinload(Student.skills),
                selectinload(Student.certifications),
                selectinload(Student.projects),
                selectinload(Student.college)
            )
        )
        students = result.scalars().all()
        
        logger.info(f"Found {len(students)} students")
        
        if len(students) == 0:
            logger.warning("No students found in database. Please seed students first.")
            return
        
        placement_records = []
        placed_count = 0
        total_salary = 0.0
        branch_stats = {}
        tier_stats = {}
        
        for student in students:
            # Get college tier
            college_tier = student.college.subscription_tier if student.college else "basic"
            
            # Calculate placement probability
            placement_prob = calculate_placement_probability(student, college_tier)
            
            # Determine if placed (with some randomness)
            is_placed = random.random() < placement_prob
            
            if is_placed:
                # Generate salary
                salary = generate_salary(student, college_tier)
                
                # Select company and title
                company, job_title = select_company_and_title(student, salary, college_tier)
                
                # Determine if core branch
                is_core = student.branch in ["CSE", "IT", "ECE", "Mechanical", "Civil", "Electrical"]
                
                # Location based on company
                if company in TOP_COMPANIES:
                    location = random.choice(["Bangalore", "Hyderabad", "Pune", "Gurgaon", "Mumbai"])
                elif company in LOCAL_COMPANIES:
                    location = random.choice(["Bhubaneswar", "Cuttack", "Rourkela"])
                else:
                    location = random.choice(["Bangalore", "Hyderabad", "Chennai", "Delhi", "Pune", "Bhubaneswar"])
                
                # Create placement record
                placement = PlacementOutcome(
                    student_id=student.id,
                    company_name=company,
                    job_title=job_title,
                    salary_lpa=round(salary, 2),
                    placement_type="campus_placement",
                    placed=True,
                    placement_year=2024,
                    location=location,
                    is_core_branch=is_core,
                    created_at=datetime.utcnow()
                )
                
                placed_count += 1
                total_salary += salary
                
                # Update stats
                branch = student.branch if student.branch else "Unknown"
                branch_stats[branch] = branch_stats.get(branch, {"count": 0, "total_salary": 0})
                branch_stats[branch]["count"] += 1
                branch_stats[branch]["total_salary"] += salary
                
                tier_stats[college_tier] = tier_stats.get(college_tier, {"placed": 0, "total": 0})
                tier_stats[college_tier]["placed"] += 1
                
            else:
                # Not placed - create record with placed=False
                placement = PlacementOutcome(
                    student_id=student.id,
                    company_name="N/A",
                    job_title="N/A",
                    salary_lpa=0.0,
                    placement_type="not_placed",
                    placed=False,
                    placement_year=2024,
                    location=None,
                    is_core_branch=False,
                    created_at=datetime.utcnow()
                )
            
            # Update tier stats
            if college_tier not in tier_stats:
                tier_stats[college_tier] = {"placed": 0, "total": 0}
            tier_stats[college_tier]["total"] += 1
            
            placement_records.append(placement)
        
        # Bulk insert all placement records
        session.add_all(placement_records)
        await session.commit()
        
        logger.info(f"✓ Successfully seeded {len(placement_records)} placement records")
        logger.info(f"✓ Placed students: {placed_count}/{len(students)} ({placed_count/len(students)*100:.1f}%)")
        
        if placed_count > 0:
            logger.info(f"✓ Average salary: ₹{total_salary/placed_count:.2f} LPA")
            
            logger.info("\n--- Placement Statistics by Branch ---")
            for branch, stats in sorted(branch_stats.items()):
                avg_sal = stats["total_salary"] / stats["count"]
                logger.info(f"{branch}: {stats['count']} placed, Avg Salary: ₹{avg_sal:.2f} LPA")
            
            logger.info("\n--- Placement Rate by College Tier ---")
            for tier, stats in sorted(tier_stats.items()):
                rate = (stats["placed"] / stats["total"]) * 100 if stats["total"] > 0 else 0
                logger.info(f"{tier}: {stats['placed']}/{stats['total']} ({rate:.1f}%)")
    
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed_placement_data())

