"""
Generate alumni success stories for demo database.

Creates 50 alumni with:
- Career progression timelines (college to current role)
- Realistic salary growth patterns
- Multiple career stages
- Diverse career paths
"""

import asyncio
import sys
import os
import random
import argparse
from datetime import datetime, timedelta
from typing import List, Dict

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'backend'))

import numpy as np
from faker import Faker
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from models.student import Student
from models.college import College
from models.placement_outcome import PlacementOutcome
from models.student_skill import StudentSkill
from models.certification import Certification
from models.project import Project
from config import settings
from core.security import hash_password

# Initialize Faker
fake = Faker('en_IN')
Faker.seed(42)
random.seed(42)
np.random.seed(42)

# Career progression templates
CAREER_PATHS = {
    'Software Engineer': {
        'stages': [
            {'title': 'Junior Developer', 'salary_range': (4.5, 6), 'duration_years': 2},
            {'title': 'Senior Developer', 'salary_range': (8, 12), 'duration_years': 2},
            {'title': 'Tech Lead', 'salary_range': (15, 22), 'duration_years': None}
        ],
        'companies': ['Startup', 'Product Company', 'MNC'],
        'skills': ['Python', 'Java', 'JavaScript', 'React', 'Node.js', 'AWS', 'Docker', 'Kubernetes']
    },
    'Data Scientist': {
        'stages': [
            {'title': 'Data Analyst', 'salary_range': (5, 7), 'duration_years': 2},
            {'title': 'Data Scientist', 'salary_range': (10, 15), 'duration_years': 2},
            {'title': 'Senior Data Scientist', 'salary_range': (20, 30), 'duration_years': None}
        ],
        'companies': ['Consulting', 'E-commerce', 'FAANG'],
        'skills': ['Python', 'Machine Learning', 'SQL', 'TensorFlow', 'Pandas', 'Statistics', 'Deep Learning']
    },
    'Product Manager': {
        'stages': [
            {'title': 'Associate Product Manager', 'salary_range': (6, 8), 'duration_years': 2},
            {'title': 'Product Manager', 'salary_range': (12, 18), 'duration_years': 3},
            {'title': 'Senior Product Manager', 'salary_range': (22, 35), 'duration_years': None}
        ],
        'companies': ['Startup', 'Mid-size Company', 'Unicorn'],
        'skills': ['Product Management', 'Agile', 'Analytics', 'Leadership', 'Communication', 'Strategy']
    },
    'DevOps Engineer': {
        'stages': [
            {'title': 'Junior DevOps Engineer', 'salary_range': (5, 7), 'duration_years': 2},
            {'title': 'DevOps Engineer', 'salary_range': (9, 14), 'duration_years': 2},
            {'title': 'Senior DevOps Engineer', 'salary_range': (16, 25), 'duration_years': None}
        ],
        'companies': ['IT Services', 'Cloud Company', 'Tech Giant'],
        'skills': ['Docker', 'Kubernetes', 'AWS', 'Jenkins', 'CI/CD', 'Linux', 'Python', 'Terraform']
    },
    'Entrepreneur': {
        'stages': [
            {'title': 'Software Engineer', 'salary_range': (5, 7), 'duration_years': 1},
            {'title': 'Founder & CEO', 'salary_range': (0, 10), 'duration_years': None}
        ],
        'companies': ['MNC', 'Own Startup'],
        'skills': ['Leadership', 'Business Strategy', 'Product Development', 'Fundraising', 'Team Building']
    },
    'Researcher': {
        'stages': [
            {'title': 'MS Student', 'salary_range': (0, 0), 'duration_years': 2},
            {'title': 'Research Scientist', 'salary_range': (25, 40), 'duration_years': None}
        ],
        'companies': ['University', 'Research Lab'],
        'skills': ['Research', 'Machine Learning', 'Deep Learning', 'Publications', 'Python', 'TensorFlow']
    }
}

BRANCHES = [
    'Computer Science & Engineering',
    'Information Technology',
    'Electronics & Communication Engineering',
    'Mechanical Engineering'
]

GRADUATION_YEARS = [2018, 2019, 2020, 2021]

ADVICE_POOL = [
    "Focus on building strong fundamentals and never stop learning.",
    "Network actively and build meaningful professional relationships.",
    "Work on real projects that solve actual problems.",
    "Don't be afraid to take calculated risks in your career.",
    "Continuously upskill and stay updated with industry trends.",
    "Seek mentorship from experienced professionals in your field.",
    "Build a strong GitHub portfolio to showcase your work.",
    "Participate in hackathons and coding competitions.",
    "Learn to communicate effectively and present your ideas.",
    "Focus on understanding business context, not just technology."
]


async def generate_demo_alumni(num_alumni: int = 50) -> None:
    """
    Generate demo alumni with career progression stories.
    
    Args:
        num_alumni: Number of alumni to generate (default 50)
    """
    print(f"\n{'='*60}")
    print(f"Starting Demo Alumni Generation")
    print(f"{'='*60}\n")
    print(f"Target: {num_alumni} alumni success stories")
    print(f"Estimated time: 1 minute\n")
    
    # Create async engine and session
    engine = create_async_engine(settings.SQLALCHEMY_DATABASE_URI, echo=False)
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        # Query all colleges
        result = await session.execute("SELECT id, name FROM colleges")
        colleges = result.fetchall()
        
        if not colleges:
            print("⚠️  No colleges found in database.")
            return
        
        print(f"✓ Found {len(colleges)} colleges\n")
        
        alumni_created = 0
        total_starting_salary = 0
        total_current_salary = 0
        
        for i in range(num_alumni):
            # Select career path
            career_path_name = random.choice(list(CAREER_PATHS.keys()))
            career_path = CAREER_PATHS[career_path_name]
            
            # Generate student profile
            first_name = fake.first_name()
            last_name = fake.last_name()
            email = f"alumni.{first_name.lower()}.{last_name.lower()}{i}@odisha.edu"
            
            # High performers (alumni are successful students)
            cgpa = round(random.uniform(7.5, 9.5), 2)
            graduation_year = random.choice(GRADUATION_YEARS)
            college = random.choice(colleges)
            branch = random.choice(BRANCHES)
            
            # Create student
            student = Student(
                email=email,
                password_hash=hash_password("Demo@123"),
                first_name=first_name,
                last_name=last_name,
                college_id=college[0],
                branch=branch,
                year=4,  # Graduated
                cgpa=cgpa,
                phone=fake.phone_number()[:15],
                github_url=f"https://github.com/{fake.user_name()}",
                linkedin_url=f"https://linkedin.com/in/{fake.user_name()}",
                is_active=True,
                created_at=datetime(graduation_year, 6, 1) - timedelta(days=1460)  # 4 years before graduation
            )
            session.add(student)
            await session.flush()
            
            # Add skills (10-20 skills for successful alumni)
            skill_count = random.randint(10, 20)
            path_skills = career_path['skills']
            
            for skill_name in random.sample(path_skills, min(skill_count, len(path_skills))):
                student_skill = StudentSkill(
                    student_id=student.id,
                    skill_name=skill_name,
                    proficiency_level=random.randint(3, 5),
                    verified=True,
                    source='certification',
                    years_of_experience=random.randint(2, 5)
                )
                session.add(student_skill)
            
            # Add certifications (3-8 for successful alumni)
            cert_count = random.randint(3, 8)
            for _ in range(cert_count):
                cert_name = f"{random.choice(path_skills)} Professional Certification"
                issue_date = datetime(graduation_year, 1, 1) - timedelta(days=random.randint(180, 730))
                
                certification = Certification(
                    student_id=student.id,
                    certification_name=cert_name,
                    issuing_organization=random.choice(['Coursera', 'Udemy', 'AWS', 'Google', 'Microsoft']),
                    issue_date=issue_date,
                    verified=True
                )
                session.add(certification)
            
            # Add projects (4-8 for successful alumni)
            project_count = random.randint(4, 8)
            for j in range(project_count):
                project_title = f"{random.choice(['Advanced', 'Innovative', 'Smart', 'AI-powered'])} {random.choice(['System', 'Platform', 'Application', 'Tool'])}"
                tech_stack = random.sample(path_skills, min(4, len(path_skills)))
                
                start_date = datetime(graduation_year, 1, 1) - timedelta(days=random.randint(365, 1095))
                end_date = start_date + timedelta(days=random.randint(60, 180))
                
                project = Project(
                    student_id=student.id,
                    title=project_title,
                    description=fake.text(max_nb_chars=400),
                    tech_stack=', '.join(tech_stack),
                    github_url=f"https://github.com/{fake.user_name()}/{project_title.lower().replace(' ', '-')}",
                    start_date=start_date,
                    end_date=end_date,
                    is_featured=True
                )
                session.add(project)
            
            # Create career progression
            current_year = graduation_year
            career_story_parts = []
            
            for stage_idx, stage in enumerate(career_path['stages']):
                company_type = career_path['companies'][min(stage_idx, len(career_path['companies']) - 1)]
                
                # Generate company name
                if company_type in ['FAANG', 'Tech Giant']:
                    company_name = random.choice(['Amazon', 'Microsoft', 'Google', 'Meta', 'Apple'])
                elif company_type == 'Unicorn':
                    company_name = random.choice(['Flipkart', 'Paytm', 'Swiggy', 'Zomato', 'PhonePe'])
                elif company_type in ['MNC', 'IT Services']:
                    company_name = random.choice(['TCS', 'Infosys', 'Wipro', 'Cognizant', 'Accenture'])
                else:
                    company_name = f"{fake.company().split()[0]} {random.choice(['Tech', 'Solutions', 'Labs'])}"
                
                # Calculate salary (in LPA)
                salary_min, salary_max = stage['salary_range']
                salary_lpa = round(random.uniform(salary_min, salary_max), 1)
                
                # Create placement outcome
                placement = PlacementOutcome(
                    student_id=student.id,
                    company_name=company_name,
                    job_title=stage['title'],
                    salary_lpa=salary_lpa,
                    placement_year=current_year,
                    placement_type='on_campus' if stage_idx == 0 else 'off_campus',
                    placed=True,
                    offer_letter_verified=True
                )
                session.add(placement)
                
                # Track for statistics
                if stage_idx == 0:
                    total_starting_salary += salary_lpa
                if stage['duration_years'] is None:  # Current role
                    total_current_salary += salary_lpa
                
                # Build story
                if stage_idx == 0:
                    career_story_parts.append(f"Started career as {stage['title']} at {company_name} in {current_year} with ₹{salary_lpa} LPA")
                else:
                    career_story_parts.append(f"Moved to {company_name} as {stage['title']} earning ₹{salary_lpa} LPA")
                
                # Move to next stage
                if stage['duration_years']:
                    current_year += stage['duration_years']
            
            # Create alumni story
            advice = random.choice(ADVICE_POOL)
            full_story = '. '.join(career_story_parts) + f". Key advice: {advice}"
            
            # Update student with alumni story (using description field)
            student.bio = full_story
            student.career_readiness_score = random.randint(85, 98)  # High CRS for successful alumni
            
            alumni_created += 1
            
            # Commit in batches
            if alumni_created % 10 == 0:
                await session.commit()
                print(f"Generated {alumni_created}/{num_alumni} alumni...")
        
        # Final commit
        await session.commit()
        
        print(f"\n✓ Successfully created {alumni_created} alumni")
        
        # Calculate statistics
        avg_starting_salary = total_starting_salary / alumni_created if alumni_created > 0 else 0
        avg_current_salary = total_current_salary / alumni_created if alumni_created > 0 else 0
        avg_growth = avg_current_salary - avg_starting_salary
        
        print(f"\n{'='*60}")
        print(f"Generation Statistics")
        print(f"{'='*60}\n")
        print(f"Total alumni: {alumni_created}")
        print(f"Average starting salary: ₹{avg_starting_salary:.1f} LPA")
        print(f"Average current salary: ₹{avg_current_salary:.1f} LPA")
        print(f"Average salary growth: ₹{avg_growth:.1f} LPA")
        
        # Career path distribution
        print(f"\nCareer Path Distribution:")
        for path_name in CAREER_PATHS.keys():
            count = alumni_created // len(CAREER_PATHS)  # Approximate
            print(f"  {path_name}: ~{count} alumni")
        
        print(f"\n{'='*60}")
        print(f"Demo Alumni Generation Complete!")
        print(f"{'='*60}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Generate demo alumni for O_Disha platform')
    parser.add_argument('--count', type=int, default=50, help='Number of alumni to generate (default: 50)')
    
    args = parser.parse_args()
    
    asyncio.run(generate_demo_alumni(args.count))

