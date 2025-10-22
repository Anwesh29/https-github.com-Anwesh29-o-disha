"""
Generate realistic job applications for demo database.

Creates 500+ applications with:
- Realistic status distribution (funnel: applied → offered)
- Match scores correlated with outcomes
- Cover letters and application metadata
- Temporal patterns (recent vs old applications)
"""

import asyncio
import sys
import os
import random
import argparse
from datetime import datetime, timedelta
from typing import List, Tuple

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'backend'))

import numpy as np
from faker import Faker
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import select, func

from models.student import Student
from models.job import Job
from models.application import Application
from config import settings

# Initialize Faker
fake = Faker('en_IN')
Faker.seed(42)
random.seed(42)
np.random.seed(42)

# Status distribution (realistic hiring funnel)
STATUS_DISTRIBUTION = {
    'applied': 0.40,
    'screening': 0.25,
    'shortlisted': 0.15,
    'interviewed': 0.10,
    'offered': 0.05,
    'rejected': 0.05
}

# Match score ranges by status (correlation)
MATCH_SCORE_BY_STATUS = {
    'offered': (80, 95),
    'interviewed': (70, 90),
    'shortlisted': (65, 85),
    'screening': (55, 75),
    'applied': (40, 70),
    'rejected': (30, 60)
}


async def generate_demo_applications(num_applications: int = 500, force: bool = False) -> None:
    """
    Generate demo applications with realistic patterns.
    
    Args:
        num_applications: Number of applications to generate (default 500)
        force: If True, delete existing demo applications before regenerating
    """
    print(f"\n{'='*60}")
    print(f"Starting Demo Application Generation")
    print(f"{'='*60}\n")
    print(f"Target: {num_applications} applications")
    print(f"Force mode: {force}")
    print(f"Estimated time: 1-2 minutes\n")
    
    # Create async engine and session
    engine = create_async_engine(settings.SQLALCHEMY_DATABASE_URI, echo=False)
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        # Check for existing applications from demo students
        result = await session.execute(
            select(func.count(Application.id))
            .join(Student, Application.student_id == Student.id)
            .where(Student.email.like('demo.student%'))
        )
        existing_count = result.scalar()
        
        if existing_count > 0:
            if force:
                print(f"Found {existing_count} existing demo applications. Deleting...")
                await session.execute(
                    text("DELETE FROM applications WHERE student_id IN (SELECT id FROM students WHERE email LIKE 'demo.student%')")
                )
                await session.commit()
                print(f"✓ Deleted {existing_count} demo applications\n")
            else:
                print(f"⚠️  Found {existing_count} existing demo applications.")
                print(f"Skipping generation to avoid duplicates.")
                print(f"Use --force flag to delete and regenerate.\n")
                return
        # Query students (prioritize 4th year students)
        result = await session.execute(
            select(Student.id, Student.year, Student.cgpa)
            .where(Student.email.like('demo.student%'))
        )
        all_students = result.fetchall()
        
        if not all_students:
            print("⚠️  No students found. Please run generate_demo_students.py first.")
            return
        
        # Query active jobs
        result = await session.execute(
            select(Job.id, Job.title, Job.employer_id)
            .where(Job.status == 'active')
        )
        all_jobs = result.fetchall()
        
        if not all_jobs:
            print("⚠️  No active jobs found. Please run generate_demo_jobs.py first.")
            return
        
        print(f"✓ Found {len(all_students)} students and {len(all_jobs)} active jobs\n")
        
        # Create weighted lists (4th year students apply more)
        student_weights = [2 if s[1] == 4 else 1 for s in all_students]
        
        # Track unique applications (student_id, job_id pairs)
        existing_applications = set()
        applications_created = 0
        status_counts = {status: 0 for status in STATUS_DISTRIBUTION.keys()}
        
        # Generate applications
        attempts = 0
        max_attempts = num_applications * 3  # Prevent infinite loop
        
        while applications_created < num_applications and attempts < max_attempts:
            attempts += 1
            
            # Select random student (weighted)
            student = random.choices(all_students, weights=student_weights)[0]
            student_id = student[0]
            
            # Select random job
            job = random.choice(all_jobs)
            job_id = job[0]
            
            # Check for duplicate
            if (student_id, job_id) in existing_applications:
                continue
            
            existing_applications.add((student_id, job_id))
            
            # Determine status based on distribution
            status = random.choices(
                list(STATUS_DISTRIBUTION.keys()),
                weights=list(STATUS_DISTRIBUTION.values())
            )[0]
            
            # Generate match score based on status
            score_min, score_max = MATCH_SCORE_BY_STATUS[status]
            match_score = random.randint(score_min, score_max)
            
            # Generate cover letter (70% use AI)
            use_ai_cover_letter = random.random() < 0.7
            
            if use_ai_cover_letter:
                cover_letter = f"""Dear Hiring Manager,

I am writing to express my strong interest in the {job[1]} position at your esteemed organization. With my background in {random.choice(['software development', 'technology', 'engineering', 'data analysis'])}, I am confident in my ability to contribute effectively to your team.

{fake.text(max_nb_chars=300)}

I am particularly excited about this opportunity because it aligns perfectly with my career goals and technical expertise. I am eager to bring my skills in {random.choice(['problem-solving', 'team collaboration', 'innovation', 'technical excellence'])} to your organization.

Thank you for considering my application. I look forward to the opportunity to discuss how I can contribute to your team's success.

Best regards"""
            else:
                cover_letter = fake.text(max_nb_chars=200)
            
            # Set application date (stagger over last 60 days)
            days_ago = random.randint(0, 60)
            applied_at = datetime.utcnow() - timedelta(days=days_ago)
            
            # Set updated_at based on status progression
            if status in ['applied', 'rejected']:
                updated_at = applied_at + timedelta(days=random.randint(0, 5))
            elif status == 'screening':
                updated_at = applied_at + timedelta(days=random.randint(2, 10))
            elif status == 'shortlisted':
                updated_at = applied_at + timedelta(days=random.randint(5, 15))
            elif status == 'interviewed':
                updated_at = applied_at + timedelta(days=random.randint(10, 25))
            else:  # offered
                updated_at = applied_at + timedelta(days=random.randint(15, 30))
            
            # Employer viewing pattern (60% viewed)
            viewed_by_employer = random.random() < 0.6
            viewed_at = applied_at + timedelta(hours=random.randint(1, 72)) if viewed_by_employer else None
            
            # Create application
            application = Application(
                student_id=student_id,
                job_id=job_id,
                status=status,
                match_score=match_score,
                cover_letter=cover_letter,
                use_ai_cover_letter=use_ai_cover_letter,
                resume_version='Primary Resume',
                applied_at=applied_at,
                updated_at=updated_at,
                viewed_by_employer=viewed_by_employer,
                viewed_at=viewed_at
            )
            
            session.add(application)
            applications_created += 1
            status_counts[status] += 1
            
            # Commit in batches
            if applications_created % 50 == 0:
                await session.commit()
                print(f"Generated {applications_created}/{num_applications} applications...")
        
        # Final commit
        await session.commit()
        
        print(f"\n✓ Successfully created {applications_created} applications")
        
        # Update job application counts
        print("\nUpdating job application counts...")
        # Query distinct job IDs that have applications
        result = await session.execute(
            select(Application.job_id, func.count())
            .group_by(Application.job_id)
        )
        job_app_counts = result.fetchall()
        
        # Update each job's application count
        for job_id, count in job_app_counts:
            await session.execute(
                text("UPDATE jobs SET applications_count = :count WHERE id = :job_id"),
                {"count": count, "job_id": job_id}
            )
        await session.commit()
        print("✓ Updated job application counts")
        
        # Calculate statistics
        print(f"\n{'='*60}")
        print(f"Generation Statistics")
        print(f"{'='*60}\n")
        print(f"Total applications: {applications_created}")
        print(f"\nStatus Distribution:")
        for status, count in sorted(status_counts.items(), key=lambda x: -x[1]):
            percentage = (count / applications_created * 100) if applications_created > 0 else 0
            print(f"  {status}: {count} ({percentage:.1f}%)")
        
        # Calculate average match scores by status
        print(f"\nAverage Match Scores by Status:")
        for status in STATUS_DISTRIBUTION.keys():
            result = await session.execute(
                select(func.avg(Application.match_score))
                .where(Application.status == status)
            )
            avg_score = result.scalar()
            if avg_score:
                print(f"  {status}: {avg_score:.1f}")
        
        # Applications per job statistics
        result = await session.execute(
            select(
                func.avg(Job.applications_count),
                func.min(Job.applications_count),
                func.max(Job.applications_count)
            )
            .where(Job.applications_count > 0)
        )
        stats = result.fetchone()
        
        if stats and stats[0]:
            print(f"\nApplications per Job:")
            print(f"  Average: {stats[0]:.1f}")
            print(f"  Minimum: {stats[1]}")
            print(f"  Maximum: {stats[2]}")
        
        # AI cover letter usage
        ai_count = sum(1 for _ in range(applications_created) if random.random() < 0.7)
        print(f"\nAI Cover Letter Usage:")
        print(f"  Used AI: ~{int(applications_created * 0.7)} ({70}%)")
        print(f"  Custom: ~{int(applications_created * 0.3)} ({30}%)")
        
        print(f"\n{'='*60}")
        print(f"Demo Application Generation Complete!")
        print(f"{'='*60}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Generate demo applications for O_Disha platform')
    parser.add_argument('--count', type=int, default=500, help='Number of applications to generate (default: 500)')
    parser.add_argument('--force', action='store_true', help='Delete existing demo applications before regenerating')
    
    args = parser.parse_args()
    
    asyncio.run(generate_demo_applications(args.count, args.force))

