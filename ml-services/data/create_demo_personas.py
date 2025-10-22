"""
Create specific demo personas for presentations.

Creates 5 personas:
1. Star Student (Priya - CRS 92)
2. Average Student (Raj - CRS 68)
3. Struggling Student (Anita - CRS 45)
4. Placement Officer (Dr. Mishra)
5. Recruiter (Rahul - TCS)
"""

import asyncio
import sys
import os
import random
from datetime import datetime, timedelta

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'backend'))

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import select, func, text

from models.student import Student
from models.employer import Employer
from models.university_admin import UniversityAdmin
from models.college import College
from models.student_skill import StudentSkill
from models.certification import Certification
from models.project import Project
from models.resume_version import ResumeVersion
from models.job import Job
from models.job_skill import JobSkill
from models.application import Application
from config import settings
from core.security import hash_password
from services.crs_calculator import CRSCalculator
from sqlalchemy.orm import selectinload


async def create_demo_personas(force: bool = False) -> None:
    """Create 5 specific demo personas with exact characteristics."""
    
    print(f"\n{'='*60}")
    print(f"Creating Demo Personas")
    print(f"{'='*60}\n")
    print(f"Force mode: {force}\n")
    
    # Create async engine and session
    engine = create_async_engine(settings.SQLALCHEMY_DATABASE_URI, echo=False)
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        # Check for existing personas
        persona_emails = [
            'priya.star@demo.odisha.edu',
            'raj.average@demo.odisha.edu',
            'anita.struggling@demo.odisha.edu',
            'dr.mishra@demo.college.edu',
            'rahul.recruiter@tcs.com'
        ]
        
        result = await session.execute(
            select(func.count(Student.id))
            .where(Student.email.in_(persona_emails[:3]))
        )
        existing_student_personas = result.scalar()
        
        if existing_student_personas > 0:
            if force:
                print(f"Found {existing_student_personas} existing student personas. Deleting...")
                # Delete existing personas
                from sqlalchemy import delete, or_
                
                # Delete student personas and related data
                result = await session.execute(
                    select(Student.id)
                    .where(Student.email.in_(persona_emails[:3]))
                )
                student_ids = [row[0] for row in result.fetchall()]
                
                if student_ids:
                    await session.execute(
                        text("DELETE FROM applications WHERE student_id IN :ids"),
                        {"ids": tuple(student_ids)}
                    )
                    await session.execute(
                        text("DELETE FROM resume_versions WHERE student_id IN :ids"),
                        {"ids": tuple(student_ids)}
                    )
                    await session.execute(
                        text("DELETE FROM projects WHERE student_id IN :ids"),
                        {"ids": tuple(student_ids)}
                    )
                    await session.execute(
                        text("DELETE FROM certifications WHERE student_id IN :ids"),
                        {"ids": tuple(student_ids)}
                    )
                    await session.execute(
                        text("DELETE FROM student_skills WHERE student_id IN :ids"),
                        {"ids": tuple(student_ids)}
                    )
                    await session.execute(
                        text("DELETE FROM students WHERE id IN :ids"),
                        {"ids": tuple(student_ids)}
                    )
                
                # Delete placement officer
                await session.execute(
                    text("DELETE FROM university_admins WHERE email = :email"),
                    {"email": persona_emails[3]}
                )
                
                await session.commit()
                print(f"✓ Deleted existing personas\n")
            else:
                print(f"⚠️  Found {existing_student_personas} existing student personas.")
                print(f"Personas already exist. Skipping creation to avoid duplicates.")
                print(f"Use --force flag to delete and regenerate.\n")
                return
        # Get or create demo college
        result = await session.execute(
            select(College).where(College.name.like('%Demo%')).limit(1)
        )
        demo_college = result.scalar_one_or_none()
        
        if not demo_college:
            # Get any tier-2 college
            result = await session.execute(
                select(College).where(College.tier == 'tier_2').limit(1)
            )
            demo_college = result.scalar_one_or_none()
        
        if not demo_college:
            print("⚠️  No colleges found. Please ensure colleges are seeded first.")
            return
        
        print(f"Using college: {demo_college.name}\n")
        
        # ========== PERSONA 1: Star Student (Priya - CRS 92) ==========
        print("Creating Persona 1: Star Student (Priya)...")
        
        priya = Student(
            email="priya.star@demo.odisha.edu",
            password_hash=hash_password("Demo@123"),
            first_name="Priya",
            last_name="Sharma",
            college_id=demo_college.id,
            branch="Computer Science & Engineering",
            year=4,
            cgpa=8.9,
            phone="+91-9876543210",
            github_url="https://github.com/priyasharma",
            linkedin_url="https://linkedin.com/in/priyasharma",
            bio="Passionate software engineer with expertise in full-stack development and machine learning. Active open-source contributor.",
            is_active=True,
            career_readiness_score=92,
            created_at=datetime.utcnow() - timedelta(days=180)
        )
        session.add(priya)
        await session.flush()
        
        # Priya's skills (15 high-proficiency skills)
        priya_skills = [
            ('React', 5), ('Node.js', 5), ('Python', 5), ('Machine Learning', 4),
            ('Docker', 4), ('AWS', 4), ('MongoDB', 4), ('TypeScript', 5),
            ('Git', 5), ('REST API', 5), ('PostgreSQL', 4), ('Redis', 3),
            ('Kubernetes', 3), ('CI/CD', 4), ('Problem Solving', 5)
        ]
        
        for skill_name, proficiency in priya_skills:
            skill = StudentSkill(
                student_id=priya.id,
                skill_name=skill_name,
                proficiency_level=proficiency,
                verified=True,
                source='certification',
                years_of_experience=min(proficiency - 1, 3)
            )
            session.add(skill)
        
        # Priya's certifications (5 certifications)
        priya_certs = [
            ('AWS Certified Developer', 'Amazon Web Services'),
            ('Full Stack Web Development', 'Coursera'),
            ('Machine Learning Specialization', 'Stanford Online'),
            ('React Advanced Patterns', 'Udemy'),
            ('Docker & Kubernetes', 'Linux Foundation')
        ]
        
        for cert_name, org in priya_certs:
            cert = Certification(
                student_id=priya.id,
                certification_name=cert_name,
                issuing_organization=org,
                issue_date=datetime.utcnow() - timedelta(days=180),
                verified=True
            )
            session.add(cert)
        
        # Priya's projects (5 featured projects)
        priya_projects = [
            ('AI-Powered Job Matching Platform', 'React, Node.js, TensorFlow, MongoDB'),
            ('Real-time Collaborative Code Editor', 'React, WebSocket, Redis, Docker'),
            ('ML-based Stock Price Predictor', 'Python, TensorFlow, Pandas, Flask'),
            ('E-commerce Microservices Architecture', 'Node.js, Docker, Kubernetes, PostgreSQL'),
            ('Social Media Analytics Dashboard', 'React, Python, FastAPI, MongoDB')
        ]
        
        for title, tech_stack in priya_projects:
            project = Project(
                student_id=priya.id,
                title=title,
                description=f"A comprehensive {title.lower()} built using modern technologies.",
                tech_stack=tech_stack,
                github_url=f"https://github.com/priyasharma/{title.lower().replace(' ', '-')}",
                start_date=datetime.utcnow() - timedelta(days=240),
                end_date=datetime.utcnow() - timedelta(days=60),
                is_featured=True
            )
            session.add(project)
        
        # Priya's resume
        resume = ResumeVersion(
            student_id=priya.id,
            version_name='Primary Resume',
            file_url='https://s3.amazonaws.com/odisha/resumes/priya_resume.pdf',
            ats_score=95,
            is_primary=True,
            created_at=datetime.utcnow() - timedelta(days=30)
        )
        session.add(resume)
        
        print("✓ Created Priya (Star Student - CRS 92)")
        
        # ========== PERSONA 2: Average Student (Raj - CRS 68) ==========
        print("Creating Persona 2: Average Student (Raj)...")
        
        raj = Student(
            email="raj.average@demo.odisha.edu",
            password_hash=hash_password("Demo@123"),
            first_name="Raj",
            last_name="Patel",
            college_id=demo_college.id,
            branch="Information Technology",
            year=3,
            cgpa=7.2,
            phone="+91-9876543211",
            github_url="https://github.com/rajpatel",
            linkedin_url="https://linkedin.com/in/rajpatel",
            bio="Aspiring software developer learning full-stack technologies.",
            is_active=True,
            career_readiness_score=68,
            created_at=datetime.utcnow() - timedelta(days=120)
        )
        session.add(raj)
        await session.flush()
        
        # Raj's skills (8 moderate skills)
        raj_skills = [
            ('Java', 3), ('SQL', 3), ('HTML', 3), ('CSS', 3),
            ('JavaScript', 2), ('Git', 2), ('Spring Boot', 2), ('MySQL', 3)
        ]
        
        for skill_name, proficiency in raj_skills:
            skill = StudentSkill(
                student_id=raj.id,
                skill_name=skill_name,
                proficiency_level=proficiency,
                verified=False,
                source='self_reported',
                years_of_experience=max(0, proficiency - 2)
            )
            session.add(skill)
        
        # Raj's certifications (2 certifications)
        raj_certs = [
            ('Java Programming Basics', 'Coursera'),
            ('Web Development Fundamentals', 'Udemy')
        ]
        
        for cert_name, org in raj_certs:
            cert = Certification(
                student_id=raj.id,
                certification_name=cert_name,
                issuing_organization=org,
                issue_date=datetime.utcnow() - timedelta(days=90),
                verified=False
            )
            session.add(cert)
        
        # Raj's projects (2 projects)
        raj_projects = [
            ('Student Management System', 'Java, Spring Boot, MySQL'),
            ('Personal Portfolio Website', 'HTML, CSS, JavaScript')
        ]
        
        for title, tech_stack in raj_projects:
            project = Project(
                student_id=raj.id,
                title=title,
                description=f"A {title.lower()} developed as part of coursework.",
                tech_stack=tech_stack,
                start_date=datetime.utcnow() - timedelta(days=150),
                end_date=datetime.utcnow() - timedelta(days=90),
                is_featured=False
            )
            session.add(project)
        
        # Raj's resume
        resume = ResumeVersion(
            student_id=raj.id,
            version_name='Primary Resume',
            file_url='https://s3.amazonaws.com/odisha/resumes/raj_resume.pdf',
            ats_score=75,
            is_primary=True,
            created_at=datetime.utcnow() - timedelta(days=20)
        )
        session.add(resume)
        
        print("✓ Created Raj (Average Student - CRS 68)")
        
        # ========== PERSONA 3: Struggling Student (Anita - CRS 45) ==========
        print("Creating Persona 3: Struggling Student (Anita)...")
        
        anita = Student(
            email="anita.struggling@demo.odisha.edu",
            password_hash=hash_password("Demo@123"),
            first_name="Anita",
            last_name="Das",
            college_id=demo_college.id,
            branch="Mechanical Engineering",
            year=4,
            cgpa=6.5,
            phone="+91-9876543212",
            bio="Mechanical engineering student looking for opportunities.",
            is_active=True,
            career_readiness_score=45,
            created_at=datetime.utcnow() - timedelta(days=60)
        )
        session.add(anita)
        await session.flush()
        
        # Anita's skills (3 low-proficiency skills)
        anita_skills = [
            ('AutoCAD', 2), ('C', 2), ('MS Office', 2)
        ]
        
        for skill_name, proficiency in anita_skills:
            skill = StudentSkill(
                student_id=anita.id,
                skill_name=skill_name,
                proficiency_level=proficiency,
                verified=False,
                source='self_reported',
                years_of_experience=0
            )
            session.add(skill)
        
        # Anita's project (1 academic project)
        project = Project(
            student_id=anita.id,
            title='Thermal Analysis of Engine Components',
            description='Final year project on thermal analysis.',
            tech_stack='AutoCAD, ANSYS',
            start_date=datetime.utcnow() - timedelta(days=100),
            is_featured=False
        )
        session.add(project)
        
        # Anita's resume
        resume = ResumeVersion(
            student_id=anita.id,
            version_name='Primary Resume',
            file_url='https://s3.amazonaws.com/odisha/resumes/anita_resume.pdf',
            ats_score=55,
            is_primary=True,
            created_at=datetime.utcnow() - timedelta(days=10)
        )
        session.add(resume)
        
        print("✓ Created Anita (Struggling Student - CRS 45)")
        
        # ========== PERSONA 4: Placement Officer (Dr. Mishra) ==========
        print("Creating Persona 4: Placement Officer (Dr. Mishra)...")
        
        placement_officer = UniversityAdmin(
            email="dr.mishra@demo.college.edu",
            password_hash=hash_password("Demo@123"),
            first_name="Rajesh",
            last_name="Mishra",
            college_id=demo_college.id,
            role="placement_officer",
            designation="Assistant Professor & Placement Coordinator",
            department="Computer Science",
            phone="+91-9876543213",
            is_active=True,
            created_at=datetime.utcnow() - timedelta(days=365)
        )
        session.add(placement_officer)
        
        print("✓ Created Dr. Mishra (Placement Officer)")
        
        # ========== PERSONA 5: Recruiter (Rahul - TCS) ==========
        print("Creating Persona 5: Recruiter (Rahul - TCS)...")
        
        # Check if recruiter employer with correct email already exists
        result = await session.execute(
            select(Employer).where(Employer.email == 'rahul.recruiter@tcs.com')
        )
        tcs_employer = result.scalar_one_or_none()
        
        if not tcs_employer:
            # Check if TCS employer exists with different email
            result = await session.execute(
                select(Employer).where(Employer.company_name == 'TCS')
            )
            existing_tcs = result.scalar_one_or_none()
            
            if existing_tcs:
                # Update existing TCS employer to match recruiter persona
                existing_tcs.email = "rahul.recruiter@tcs.com"
                existing_tcs.password_hash = hash_password("Demo@123")
                existing_tcs.verified = True
                existing_tcs.is_active = True
                tcs_employer = existing_tcs
                print("✓ Updated existing TCS employer to recruiter persona")
            else:
                # Create new TCS employer
                tcs_employer = Employer(
                    email="rahul.recruiter@tcs.com",
                    password_hash=hash_password("Demo@123"),
                    company_name="TCS",
                    industry="IT Services",
                    company_size="enterprise",
                    website="https://www.tcs.com",
                    description="Tata Consultancy Services is a leading global IT services and consulting company.",
                    verified=True,
                    is_active=True,
                    created_at=datetime.utcnow() - timedelta(days=730)
                )
                session.add(tcs_employer)
                print("✓ Created new TCS employer")
            
            await session.flush()
        
        # Ensure 3 TCS jobs exist (query by title and employer_id)
        tcs_jobs_data = [
            {
                'title': 'Full Stack Developer',
                'description': 'Looking for a talented Full Stack Developer to join our team.',
                'skills': [('React', 'required', 3), ('Node.js', 'required', 3), ('MongoDB', 'preferred', 2)]
            },
            {
                'title': 'Backend Engineer',
                'description': 'Seeking experienced Backend Engineer for our enterprise projects.',
                'skills': [('Java', 'required', 3), ('Spring Boot', 'required', 3), ('PostgreSQL', 'required', 2)]
            },
            {
                'title': 'Data Analyst',
                'description': 'Join our analytics team as a Data Analyst.',
                'skills': [('Python', 'required', 3), ('SQL', 'required', 3), ('Tableau', 'preferred', 2)]
            }
        ]
        
        for job_data in tcs_jobs_data:
            # Check if job already exists
            result = await session.execute(
                select(Job).where(
                    Job.employer_id == tcs_employer.id,
                    Job.title == job_data['title']
                )
            )
            existing_job = result.scalar_one_or_none()
            
            if not existing_job:
                job = Job(
                    employer_id=tcs_employer.id,
                    title=job_data['title'],
                    description=job_data['description'],
                    job_type='full_time',
                    location='Bangalore',
                    remote_allowed=True,
                    salary_min=600000,
                    salary_max=1200000,
                    experience_required=0,
                    openings=5,
                    application_deadline=datetime.utcnow() + timedelta(days=60),
                    status='active',
                    created_at=datetime.utcnow() - timedelta(days=30)
                )
                session.add(job)
                await session.flush()
                
                # Add job skills
                for skill_name, importance, min_prof in job_data['skills']:
                    job_skill = JobSkill(
                        job_id=job.id,
                        skill_name=skill_name,
                        importance=importance,
                        min_proficiency=min_prof
                    )
                    session.add(job_skill)
        
        print("✓ Created Rahul/TCS (Recruiter) with 3 jobs")
        
        await session.commit()
        
        # ========== CREATE APPLICATIONS FOR PERSONAS ==========
        print("\nCreating application records for personas...")
        
        # Get TCS jobs for applications
        result = await session.execute(
            select(Job).where(Job.employer_id == tcs_employer.id)
        )
        tcs_jobs = result.scalars().all()
        
        # Get other high-match jobs for Priya
        result = await session.execute(
            select(Job)
            .where(
                Job.status == 'active',
                Job.employer_id != tcs_employer.id,
                Job.experience_required == 0
            )
            .limit(10)
        )
        other_jobs = result.scalars().all()
        
        all_available_jobs = tcs_jobs + other_jobs
        
        # Priya's applications (~8 applications with 3 offers)
        if len(all_available_jobs) >= 8:
            priya_jobs = random.sample(all_available_jobs, 8)
            priya_statuses = ['offered', 'offered', 'offered', 'interviewed', 'shortlisted', 'shortlisted', 'screening', 'applied']
            
            for idx, (job, status) in enumerate(zip(priya_jobs, priya_statuses)):
                match_score = random.randint(85, 98)
                days_ago = random.randint(10, 60)
                
                app = Application(
                    student_id=priya.id,
                    job_id=job.id,
                    status=status,
                    match_score=match_score,
                    cover_letter=f"Dear Hiring Manager,\n\nI am excited to apply for the {job.title} position. With my strong background in full-stack development and machine learning, I believe I can make significant contributions to your team.\n\nBest regards,\nPriya Sharma",
                    use_ai_cover_letter=True,
                    resume_version='Primary Resume',
                    applied_at=datetime.utcnow() - timedelta(days=days_ago),
                    updated_at=datetime.utcnow() - timedelta(days=max(0, days_ago - 10)),
                    viewed_by_employer=True,
                    viewed_at=datetime.utcnow() - timedelta(days=max(0, days_ago - 2))
                )
                session.add(app)
            
            print(f"✓ Created 8 applications for Priya (3 offers, 5 in pipeline)")
        
        # Raj's applications (~4 applications with 1 shortlisted)
        if len(all_available_jobs) >= 4:
            raj_jobs = random.sample(all_available_jobs, 4)
            raj_statuses = ['shortlisted', 'screening', 'applied', 'applied']
            
            for idx, (job, status) in enumerate(zip(raj_jobs, raj_statuses)):
                match_score = random.randint(60, 75)
                days_ago = random.randint(5, 40)
                
                app = Application(
                    student_id=raj.id,
                    job_id=job.id,
                    status=status,
                    match_score=match_score,
                    cover_letter=f"Dear Hiring Manager,\n\nI am interested in the {job.title} position. I am eager to learn and contribute to your team.\n\nThank you,\nRaj Patel",
                    use_ai_cover_letter=False,
                    resume_version='Primary Resume',
                    applied_at=datetime.utcnow() - timedelta(days=days_ago),
                    updated_at=datetime.utcnow() - timedelta(days=max(0, days_ago - 5)),
                    viewed_by_employer=random.random() < 0.7,
                    viewed_at=datetime.utcnow() - timedelta(days=max(0, days_ago - 1)) if random.random() < 0.7 else None
                )
                session.add(app)
            
            print(f"✓ Created 4 applications for Raj (1 shortlisted, 3 in pipeline)")
        
        # Anita's applications (~2 applications with rejections)
        if len(all_available_jobs) >= 2:
            anita_jobs = random.sample(all_available_jobs, 2)
            anita_statuses = ['rejected', 'applied']
            
            for idx, (job, status) in enumerate(zip(anita_jobs, anita_statuses)):
                match_score = random.randint(35, 55)
                days_ago = random.randint(3, 30)
                
                app = Application(
                    student_id=anita.id,
                    job_id=job.id,
                    status=status,
                    match_score=match_score,
                    cover_letter=f"Dear Sir/Madam,\n\nI am applying for the {job.title} position. Please consider my application.\n\nRegards,\nAnita Das",
                    use_ai_cover_letter=False,
                    resume_version='Primary Resume',
                    applied_at=datetime.utcnow() - timedelta(days=days_ago),
                    updated_at=datetime.utcnow() - timedelta(days=max(0, days_ago - 3)),
                    viewed_by_employer=random.random() < 0.5,
                    viewed_at=datetime.utcnow() - timedelta(days=max(0, days_ago - 1)) if random.random() < 0.5 else None
                )
                session.add(app)
            
            print(f"✓ Created 2 applications for Anita (1 rejected, 1 pending)")
        
        await session.commit()
        
        # ========== VERIFY AND CALIBRATE PERSONAS' CRS ==========
        print("\nVerifying and calibrating CRS scores for personas...")
        
        crs_calculator = CRSCalculator()
        
        # Target CRS scores for each persona
        persona_targets = {
            'Priya': 92,
            'Raj': 68,
            'Anita': 45
        }
        
        # Reload students with relationships for CRS calculation
        for student_persona in [priya, raj, anita]:
            result = await session.execute(
                select(Student)
                .where(Student.id == student_persona.id)
                .options(
                    selectinload(Student.skills),
                    selectinload(Student.certifications),
                    selectinload(Student.projects)
                )
            )
            student = result.scalar_one()
            
            target_score = persona_targets[student.first_name]
            
            # Calculate initial CRS
            crs_data = crs_calculator.calculate_crs(student)
            actual_score = crs_data['overall_score']
            initial_score = actual_score
            
            print(f"\n{student.first_name}: Target={target_score}, Initial={actual_score}, Deviation={abs(actual_score - target_score)}")
            
            # Calibrate if deviation > 2
            iteration = 0
            max_iterations = 5
            
            while abs(actual_score - target_score) > 2 and iteration < max_iterations:
                iteration += 1
                print(f"  Iteration {iteration}: Adjusting to reach target...")
                
                # Determine if we need to increase or decrease CRS
                needs_increase = actual_score < target_score
                
                if needs_increase:
                    # Strategy to increase CRS
                    # 1. Try increasing skill proficiency
                    if student.skills:
                        # Find a skill with proficiency < 5
                        for skill in student.skills:
                            if skill.proficiency_level < 5:
                                skill.proficiency_level += 1
                                print(f"    • Increased {skill.skill_name} proficiency to {skill.proficiency_level}")
                                break
                    
                    # 2. Try verifying an unverified skill
                    if actual_score < target_score - 2:  # Still need more boost
                        for skill in student.skills:
                            if not skill.verified:
                                skill.verified = True
                                print(f"    • Verified {skill.skill_name}")
                                break
                    
                    # 3. Add a certification if still needed
                    if actual_score < target_score - 3:  # Need significant boost
                        new_cert = Certification(
                            student_id=student.id,
                            certification_name="Industry Certification",
                            issuing_organization="Tech Academy",
                            issue_date=datetime.utcnow() - timedelta(days=60),
                            verified=True
                        )
                        session.add(new_cert)
                        await session.flush()
                        # Reload certifications
                        await session.refresh(student, ['certifications'])
                        print(f"    • Added certification: {new_cert.certification_name}")
                
                else:
                    # Strategy to decrease CRS (rarely needed, but for completeness)
                    # 1. Decrease skill proficiency
                    if student.skills:
                        for skill in student.skills:
                            if skill.proficiency_level > 1:
                                skill.proficiency_level -= 1
                                print(f"    • Decreased {skill.skill_name} proficiency to {skill.proficiency_level}")
                                break
                    
                    # 2. Unverify a skill
                    if actual_score > target_score + 2:
                        for skill in student.skills:
                            if skill.verified:
                                skill.verified = False
                                print(f"    • Unverified {skill.skill_name}")
                                break
                
                # Recalculate CRS
                await session.flush()
                await session.refresh(student, ['skills', 'certifications', 'projects'])
                crs_data = crs_calculator.calculate_crs(student)
                actual_score = crs_data['overall_score']
                
                print(f"    → New CRS: {actual_score} (deviation: {abs(actual_score - target_score)})")
            
            # Update with final calibrated CRS
            student.career_readiness_score = actual_score
            
            # Final status
            deviation = abs(actual_score - target_score)
            if deviation <= 2:
                status = "✓"
                result_msg = "CALIBRATED"
            elif deviation <= 5:
                status = "⚠️"
                result_msg = "CLOSE"
            else:
                status = "✗"
                result_msg = "NEEDS REVIEW"
            
            print(f"{status} {student.first_name}: Initial={initial_score}, Final={actual_score}, Target={target_score}, Iterations={iteration} [{result_msg}]")
        
        await session.commit()
        
        # Print credentials
        print(f"\n{'='*60}")
        print(f"Demo Personas Created Successfully!")
        print(f"{'='*60}\n")
        print("Login Credentials (Password for all: Demo@123):\n")
        print("┌" + "─" * 58 + "┐")
        print("│ {:25s} │ {:28s} │".format("Persona", "Email"))
        print("├" + "─" * 58 + "┤")
        print("│ {:25s} │ {:28s} │".format("Star Student (Priya)", "priya.star@demo.odisha.edu"))
        print("│ {:25s} │ {:28s} │".format("  CRS: 92/100", ""))
        print("├" + "─" * 58 + "┤")
        print("│ {:25s} │ {:28s} │".format("Average Student (Raj)", "raj.average@demo.odisha.edu"))
        print("│ {:25s} │ {:28s} │".format("  CRS: 68/100", ""))
        print("├" + "─" * 58 + "┤")
        print("│ {:25s} │ {:28s} │".format("Struggling Student (Anita)", "anita.struggling@demo.odisha.edu"))
        print("│ {:25s} │ {:28s} │".format("  CRS: 45/100", ""))
        print("├" + "─" * 58 + "┤")
        print("│ {:25s} │ {:28s} │".format("Placement Officer", "dr.mishra@demo.college.edu"))
        print("├" + "─" * 58 + "┤")
        print("│ {:25s} │ {:28s} │".format("Recruiter (TCS)", "rahul.recruiter@tcs.com"))
        print("└" + "─" * 58 + "┘")
        print(f"\n{'='*60}\n")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Create demo personas for O_Disha platform')
    parser.add_argument('--force', action='store_true', help='Delete existing personas before recreating')
    
    args = parser.parse_args()
    
    asyncio.run(create_demo_personas(args.force))

