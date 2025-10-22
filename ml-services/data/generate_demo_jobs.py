"""
Generate realistic job postings for demo database.

Creates 200+ jobs from 100+ companies with:
- Varied company categories (top MNCs, startups, local, remote)
- Realistic salary ranges based on company tier and role
- Required skills matching job roles
- Diverse locations and job types
"""

import asyncio
import sys
import os
import random
import argparse
from datetime import datetime, timedelta
from typing import List

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'backend'))

import numpy as np
from faker import Faker
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import select, func, text

from models.job import Job
from models.job_skill import JobSkill
from models.employer import Employer
from config import settings
from core.security import hash_password

# Initialize Faker
fake = Faker('en_IN')
Faker.seed(42)
random.seed(42)
np.random.seed(42)

# Company categories
TOP_COMPANIES = [
    'TCS', 'Infosys', 'Wipro', 'Cognizant', 'Accenture',
    'Amazon', 'Microsoft', 'Google', 'Flipkart', 'Paytm'
]

TECH_SUFFIXES = ['Tech', 'Solutions', 'Labs', 'Systems', 'Innovations', 'Digital', 'Technologies']

# Job role templates by category
JOB_ROLES = {
    'Software Development': [
        'Full Stack Developer', 'Backend Engineer', 'Frontend Developer',
        'Mobile Developer', 'DevOps Engineer', 'Software Engineer',
        'React Developer', 'Node.js Developer', 'Python Developer', 'Java Developer'
    ],
    'Data Science': [
        'Data Analyst', 'Data Scientist', 'Machine Learning Engineer',
        'Business Analyst', 'Data Engineer', 'Analytics Engineer'
    ],
    'Other': [
        'QA Engineer', 'Product Manager', 'UI/UX Designer',
        'Technical Writer', 'System Administrator', 'Network Engineer',
        'Cybersecurity Analyst', 'Cloud Engineer', 'Technical Support Engineer'
    ]
}

# Skill pools by role
SKILLS_BY_ROLE = {
    'Full Stack Developer': ['JavaScript', 'React', 'Node.js', 'MongoDB', 'Express.js', 'SQL', 'Git', 'REST API'],
    'Backend Engineer': ['Java', 'Spring Boot', 'MySQL', 'PostgreSQL', 'Redis', 'Microservices', 'Docker', 'AWS'],
    'Frontend Developer': ['React', 'JavaScript', 'HTML', 'CSS', 'TypeScript', 'Redux', 'Webpack', 'Git'],
    'Mobile Developer': ['React Native', 'Flutter', 'Android', 'iOS', 'Firebase', 'REST API', 'Git'],
    'DevOps Engineer': ['Docker', 'Kubernetes', 'AWS', 'Jenkins', 'CI/CD', 'Linux', 'Python', 'Terraform'],
    'Software Engineer': ['Python', 'Java', 'Data Structures', 'Algorithms', 'SQL', 'Git', 'Problem Solving'],
    'Data Analyst': ['Python', 'SQL', 'Excel', 'Tableau', 'Power BI', 'Statistics', 'Data Visualization'],
    'Data Scientist': ['Python', 'Machine Learning', 'Statistics', 'TensorFlow', 'Pandas', 'NumPy', 'SQL'],
    'Machine Learning Engineer': ['Python', 'TensorFlow', 'PyTorch', 'Machine Learning', 'Deep Learning', 'MLOps'],
    'QA Engineer': ['Selenium', 'Testing', 'Java', 'Automation', 'JIRA', 'Agile', 'API Testing'],
    'Product Manager': ['Product Management', 'Agile', 'JIRA', 'Analytics', 'Communication', 'Leadership'],
    'UI/UX Designer': ['Figma', 'Adobe XD', 'Photoshop', 'UI Design', 'UX Research', 'Prototyping'],
    'Default': ['Communication', 'Teamwork', 'Problem Solving', 'Time Management']
}

# Industries
INDUSTRIES = [
    'IT Services', 'Product Development', 'Consulting', 'Startup',
    'E-commerce', 'Fintech', 'Healthcare Tech', 'EdTech', 'SAAS'
]

# Locations
METRO_CITIES = ['Bangalore', 'Hyderabad', 'Pune', 'Chennai', 'Mumbai', 'Gurgaon', 'Noida']
ODISHA_CITIES = ['Bhubaneswar', 'Cuttack', 'Rourkela', 'Berhampur']


async def generate_demo_jobs(num_jobs: int = 200, force: bool = False) -> None:
    """
    Generate demo jobs with realistic company and role data.
    
    Args:
        num_jobs: Number of jobs to generate (default 200)
        force: If True, delete existing demo employers and jobs before regenerating
    """
    print(f"\n{'='*60}")
    print(f"Starting Demo Job Generation")
    print(f"{'='*60}\n")
    print(f"Target: {num_jobs} jobs from 100+ companies")
    print(f"Force mode: {force}")
    print(f"Estimated time: 1 minute\n")
    
    # Create async engine and session
    engine = create_async_engine(settings.SQLALCHEMY_DATABASE_URI, echo=False)
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        # Check for existing demo jobs/employers
        result = await session.execute(
            select(func.count(Employer.id))
            .where(Employer.email.like('%@company.com'))
        )
        existing_employer_count = result.scalar()
        
        if existing_employer_count > 0:
            if force:
                print(f"Found {existing_employer_count} existing demo employers. Deleting...")
                # Delete existing demo employers and their jobs
                result = await session.execute(
                    select(Employer.id)
                    .where(Employer.email.like('%@company.com'))
                )
                employer_ids = [row[0] for row in result.fetchall()]
                
                # Delete related data first
                await session.execute(
                    text("DELETE FROM job_skills WHERE job_id IN (SELECT id FROM jobs WHERE employer_id IN :ids)"),
                    {"ids": tuple(employer_ids)}
                )
                await session.execute(
                    text("DELETE FROM applications WHERE job_id IN (SELECT id FROM jobs WHERE employer_id IN :ids)"),
                    {"ids": tuple(employer_ids)}
                )
                await session.execute(
                    text("DELETE FROM jobs WHERE employer_id IN :ids"),
                    {"ids": tuple(employer_ids)}
                )
                await session.execute(
                    text("DELETE FROM employers WHERE id IN :ids"),
                    {"ids": tuple(employer_ids)}
                )
                await session.commit()
                print(f"✓ Deleted {existing_employer_count} demo employers\n")
            else:
                print(f"⚠️  Found {existing_employer_count} existing demo employers.")
                print(f"Skipping generation to avoid uniqueness violations.")
                print(f"Use --force flag to delete and regenerate.\n")
                return
        employers = []
        
        # Category 1: Top companies (10 companies, 50 jobs - 25%)
        print("Creating top company employers...")
        for company_name in TOP_COMPANIES:
            email = f"{company_name.lower().replace(' ', '')}@company.com"
            
            employer = Employer(
                email=email,
                password_hash=hash_password("Demo@123"),
                company_name=company_name,
                industry=random.choice(['IT Services', 'Product Development', 'Consulting']),
                company_size='enterprise',
                website=f"https://{company_name.lower().replace(' ', '')}.com",
                description=f"{company_name} is a leading global IT services and consulting company.",
                verified=True,
                is_active=True,
                created_at=datetime.utcnow() - timedelta(days=random.randint(365, 1095))
            )
            session.add(employer)
            employers.append(('top', employer))
        
        await session.flush()
        
        # Category 2: Mid-tier companies (40 companies, 70 jobs - 35%)
        print("Creating mid-tier company employers...")
        for i in range(40):
            company_base = fake.company().split()[0]
            company_name = f"{company_base} {random.choice(TECH_SUFFIXES)}"
            email = f"hr{i}@{company_base.lower()}.com"
            
            employer = Employer(
                email=email,
                password_hash=hash_password("Demo@123"),
                company_name=company_name,
                industry=random.choice(INDUSTRIES),
                company_size=random.choice(['medium', 'small']),
                website=f"https://{company_base.lower()}.com",
                description=f"{company_name} is an innovative technology company.",
                verified=random.random() < 0.5,
                is_active=True,
                created_at=datetime.utcnow() - timedelta(days=random.randint(180, 730))
            )
            session.add(employer)
            employers.append(('mid', employer))
        
        await session.flush()
        
        # Category 3: Local Odisha companies (30 companies, 50 jobs - 25%)
        print("Creating local Odisha company employers...")
        for i in range(30):
            company_base = fake.company().split()[0]
            company_name = f"{company_base} {random.choice(['Odisha', 'Bhubaneswar', 'Cuttack'])} {random.choice(TECH_SUFFIXES)}"
            email = f"careers{i}@{company_base.lower()}odisha.com"
            
            employer = Employer(
                email=email,
                password_hash=hash_password("Demo@123"),
                company_name=company_name,
                industry=random.choice(INDUSTRIES),
                company_size='small',
                website=f"https://{company_base.lower()}odisha.com",
                description=f"{company_name} is a growing company based in Odisha.",
                verified=random.random() < 0.3,
                is_active=True,
                location='Bhubaneswar, Odisha',
                created_at=datetime.utcnow() - timedelta(days=random.randint(90, 545))
            )
            session.add(employer)
            employers.append(('local', employer))
        
        await session.flush()
        
        # Category 4: Remote companies (20 companies, 30 jobs - 15%)
        print("Creating remote-first company employers...")
        for i in range(20):
            company_base = fake.company().split()[0]
            company_name = f"{company_base} Remote {random.choice(TECH_SUFFIXES)}"
            email = f"remote{i}@{company_base.lower()}.com"
            
            employer = Employer(
                email=email,
                password_hash=hash_password("Demo@123"),
                company_name=company_name,
                industry=random.choice(['Startup', 'SAAS', 'Product Development']),
                company_size=random.choice(['small', 'medium']),
                website=f"https://{company_base.lower()}.com",
                description=f"{company_name} is a remote-first company.",
                verified=random.random() < 0.4,
                is_active=True,
                created_at=datetime.utcnow() - timedelta(days=random.randint(60, 365))
            )
            session.add(employer)
            employers.append(('remote', employer))
        
        await session.commit()
        print(f"✓ Created {len(employers)} employers\n")
        
        # Generate jobs
        print("Generating job postings...")
        jobs_created = 0
        
        # Distribute jobs by category (scale based on num_jobs)
        # Percentages: top 25%, mid 35%, local 25%, remote 15%
        top_count = round(num_jobs * 0.25)
        mid_count = round(num_jobs * 0.35)
        local_count = round(num_jobs * 0.25)
        remote_count = num_jobs - top_count - mid_count - local_count  # Remainder to ensure exact sum
        
        job_distribution = [
            ('top', top_count),
            ('mid', mid_count),
            ('local', local_count),
            ('remote', remote_count)
        ]
        
        for category, job_count in job_distribution:
            category_employers = [emp for cat, emp in employers if cat == category]
            
            for _ in range(job_count):
                employer = random.choice(category_employers)
                
                # Select role
                role_category = random.choice(list(JOB_ROLES.keys()))
                title = random.choice(JOB_ROLES[role_category])
                
                # Determine job type
                job_type = random.choices(
                    ['full_time', 'internship', 'contract'],
                    weights=[0.6, 0.3, 0.1]
                )[0]
                
                # Determine salary based on category and type
                if category == 'top':
                    if job_type == 'internship':
                        salary_min = 15000 * 12  # 15k/month
                        salary_max = 30000 * 12  # 30k/month
                    else:
                        salary_min = 600000  # 6 LPA
                        salary_max = 1500000  # 15 LPA
                elif category == 'mid':
                    if job_type == 'internship':
                        salary_min = 10000 * 12
                        salary_max = 20000 * 12
                    else:
                        salary_min = 400000  # 4 LPA
                        salary_max = 1000000  # 10 LPA
                elif category == 'local':
                    if job_type == 'internship':
                        salary_min = 8000 * 12
                        salary_max = 15000 * 12
                    else:
                        salary_min = 300000  # 3 LPA
                        salary_max = 800000  # 8 LPA
                else:  # remote
                    if job_type == 'internship':
                        salary_min = 12000 * 12
                        salary_max = 25000 * 12
                    else:
                        salary_min = 500000  # 5 LPA
                        salary_max = 1200000  # 12 LPA
                
                # Determine location
                if category == 'local':
                    location = random.choice(ODISHA_CITIES)
                elif category == 'remote':
                    location = 'Remote'
                else:
                    location = random.choice(METRO_CITIES)
                
                # Determine experience required
                if job_type == 'internship':
                    experience_required = 0
                else:
                    experience_required = random.choices([0, 6, 12, 24], weights=[0.7, 0.2, 0.08, 0.02])[0]
                
                # Generate description
                description = f"""
We are looking for a talented {title} to join our team at {employer.company_name}.

Responsibilities:
- Develop and maintain high-quality software solutions
- Collaborate with cross-functional teams
- Participate in code reviews and technical discussions
- Contribute to product development and innovation

Requirements:
- Strong technical skills in relevant technologies
- Good problem-solving abilities
- Excellent communication skills
- Team player with a positive attitude

{f"Experience: {experience_required} months minimum" if experience_required > 0 else "Freshers welcome to apply"}
"""
                
                # Create job
                job = Job(
                    employer_id=employer.id,
                    title=title,
                    description=description.strip(),
                    job_type=job_type,
                    location=location,
                    remote_allowed=category == 'remote' or random.random() < 0.3,
                    salary_min=int(salary_min),
                    salary_max=int(salary_max),
                    experience_required=experience_required,
                    openings=random.randint(1, 10),
                    application_deadline=datetime.utcnow() + timedelta(days=random.randint(30, 90)),
                    status='active' if random.random() < 0.9 else 'closed',
                    created_at=datetime.utcnow() - timedelta(days=random.randint(1, 60)),
                    is_featured=category == 'top' and random.random() < 0.3
                )
                session.add(job)
                await session.flush()
                
                # Add job skills
                role_skills = SKILLS_BY_ROLE.get(title, SKILLS_BY_ROLE['Default'])
                skill_count = random.randint(5, min(10, len(role_skills)))
                selected_skills = random.sample(role_skills, skill_count)
                
                for skill_name in selected_skills:
                    importance = random.choices(['required', 'preferred'], weights=[0.6, 0.4])[0]
                    min_proficiency = random.randint(2, 4) if importance == 'required' else random.randint(1, 3)
                    
                    job_skill = JobSkill(
                        job_id=job.id,
                        skill_name=skill_name,
                        importance=importance,
                        min_proficiency=min_proficiency
                    )
                    session.add(job_skill)
                
                jobs_created += 1
                
                # Commit in batches
                if jobs_created % 20 == 0:
                    await session.commit()
                    print(f"Generated {jobs_created}/{sum(jc for _, jc in job_distribution)} jobs...")
        
        # Final commit
        await session.commit()
        
        print(f"\n✓ Successfully created {jobs_created} jobs")
        
        # Calculate statistics
        print(f"\n{'='*60}")
        print(f"Generation Statistics")
        print(f"{'='*60}\n")
        
        # Query for statistics
        result = await session.execute(
            select(Job.job_type, func.count(), func.avg(Job.salary_min), func.avg(Job.salary_max))
            .group_by(Job.job_type)
        )
        stats = result.fetchall()
        
        print(f"Total jobs: {jobs_created}")
        print(f"Total employers: {len(employers)}")
        print(f"\nJob Type Distribution:")
        for stat in stats:
            print(f"  {stat[0]}: {stat[1]} jobs (avg salary: ₹{stat[2]/100000:.1f}-{stat[3]/100000:.1f} LPA)")
        
        result = await session.execute(
            select(Job.location, func.count())
            .group_by(Job.location)
            .order_by(func.count().desc())
            .limit(10)
        )
        location_stats = result.fetchall()
        
        print(f"\nTop Locations:")
        for location, count in location_stats:
            print(f"  {location}: {count} jobs")
        
        print(f"\n{'='*60}")
        print(f"Demo Job Generation Complete!")
        print(f"{'='*60}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Generate demo jobs for O_Disha platform')
    parser.add_argument('--count', type=int, default=200, help='Number of jobs to generate (default: 200)')
    parser.add_argument('--force', action='store_true', help='Delete existing demo employers/jobs before regenerating')
    
    args = parser.parse_args()
    
    asyncio.run(generate_demo_jobs(args.count, args.force))

