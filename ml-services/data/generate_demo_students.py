"""
Generate realistic student profiles for demo database.

Creates 1000+ students with:
- Diverse skills (3-15 skills per student, power law distribution)
- Realistic CGPAs (normal distribution μ=7.2, σ=1.0)
- Branch and college distributions matching BPUT demographics
- Certifications, projects, and calculated CRS scores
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

from models.student import Student
from models.college import College
from models.student_skill import StudentSkill
from models.certification import Certification
from models.project import Project
from models.resume_version import ResumeVersion
from config import settings
from core.security import hash_password

# Initialize Faker with Indian locale
fake = Faker('en_IN')
Faker.seed(42)
random.seed(42)
np.random.seed(42)

# Branch distribution (matching BPUT demographics)
BRANCH_DISTRIBUTION = {
    'Computer Science & Engineering': 0.25,
    'Information Technology': 0.15,
    'Electronics & Communication Engineering': 0.20,
    'Mechanical Engineering': 0.15,
    'Civil Engineering': 0.10,
    'Electrical & Electronics Engineering': 0.08,
    'Others': 0.07
}

# Year distribution (placement-ready students)
YEAR_DISTRIBUTION = {3: 0.45, 4: 0.55}

# Skill pools by branch
SKILLS_BY_BRANCH = {
    'Computer Science & Engineering': [
        'Python', 'Java', 'JavaScript', 'React', 'Node.js', 'SQL', 'MongoDB',
        'Docker', 'AWS', 'Machine Learning', 'Data Structures', 'Algorithms',
        'Git', 'REST API', 'TypeScript', 'Angular', 'Vue.js', 'Django', 'Flask',
        'FastAPI', 'PostgreSQL', 'Redis', 'Kubernetes', 'CI/CD', 'Microservices',
        'GraphQL', 'TensorFlow', 'PyTorch', 'Pandas', 'NumPy'
    ],
    'Information Technology': [
        'Python', 'Java', 'JavaScript', 'React', 'Node.js', 'SQL', 'MongoDB',
        'HTML', 'CSS', 'Git', 'REST API', 'TypeScript', 'Express.js', 'MySQL',
        'Firebase', 'Bootstrap', 'jQuery', 'PHP', 'WordPress', 'Linux',
        'Network Security', 'Cloud Computing', 'DevOps', 'Agile', 'JIRA'
    ],
    'Electronics & Communication Engineering': [
        'C', 'C++', 'Embedded Systems', 'VLSI', 'Signal Processing', 'MATLAB',
        'Arduino', 'IoT', 'PCB Design', 'Microcontrollers', 'Digital Electronics',
        'Analog Electronics', 'Verilog', 'VHDL', 'ARM', 'Raspberry Pi',
        'Communication Systems', '8051', 'PIC', 'Altium Designer'
    ],
    'Mechanical Engineering': [
        'AutoCAD', 'SolidWorks', 'CATIA', 'ANSYS', 'Manufacturing', 'Thermodynamics',
        'Fluid Mechanics', 'Machine Design', 'CAD/CAM', 'Finite Element Analysis',
        'CNC Programming', 'Inventor', 'CREO', 'GD&T', '3D Printing',
        'Materials Science', 'Heat Transfer', 'Robotics', 'Mechatronics', 'PLC'
    ],
    'Civil Engineering': [
        'AutoCAD', 'Revit', 'SketchUp', 'Structural Analysis', 'Construction Management',
        'STAAD Pro', 'Surveying', 'GIS', 'Concrete Technology', 'Estimation & Costing',
        'Transportation Engineering', 'Environmental Engineering', 'Geotechnical',
        'Water Resources', 'Project Planning', 'BIM', 'Primavera', 'MS Project'
    ],
    'Electrical & Electronics Engineering': [
        'MATLAB', 'PLC', 'SCADA', 'Power Systems', 'Control Systems', 'Electric Machines',
        'Power Electronics', 'AutoCAD Electrical', 'Embedded Systems', 'C', 'C++',
        'Arduino', 'Renewable Energy', 'ETAP', 'PSCAD', 'Instrumentation',
        'Electrical Design', 'Automation', 'Microcontrollers', 'Circuit Design'
    ],
    'Others': [
        'Python', 'Java', 'C', 'C++', 'MATLAB', 'AutoCAD', 'MS Office',
        'Data Analysis', 'Excel', 'PowerPoint', 'Project Management', 'Research',
        'Technical Writing', 'Laboratory Skills', 'Simulation', 'Modeling'
    ]
}

# Common soft skills for all branches
COMMON_SKILLS = [
    'Communication', 'Teamwork', 'Problem Solving', 'Leadership', 'Time Management',
    'Critical Thinking', 'Adaptability', 'Creativity', 'Presentation Skills',
    'Analytical Skills'
]

# Certification pools
CERTIFICATION_PLATFORMS = [
    'Coursera', 'Udemy', 'NPTEL', 'edX', 'Pluralsight', 'LinkedIn Learning',
    'Udacity', 'Great Learning', 'Simplilearn', 'Google'
]

CERTIFICATION_PROVIDERS = {
    'Cloud': ['AWS', 'Azure', 'Google Cloud'],
    'Programming': ['Python Institute', 'Oracle', 'Microsoft', 'Cisco'],
    'Soft Skills': ['LinkedIn', 'Dale Carnegie', 'Toastmasters']
}

# Project templates by branch
PROJECT_TEMPLATES = {
    'Computer Science & Engineering': [
        'E-commerce Platform', 'Chat Application', 'Machine Learning Model',
        'Mobile App', 'Web Scraper', 'Social Media Dashboard', 'Blog Platform',
        'Task Management System', 'Recommendation Engine', 'Face Recognition System',
        'Stock Price Predictor', 'Weather App', 'Food Delivery App', 'Quiz Platform'
    ],
    'Information Technology': [
        'Web Application', 'Mobile App', 'Database Management System',
        'Network Monitoring Tool', 'Inventory Management', 'Library System',
        'Student Portal', 'Online Examination System', 'Chatbot', 'CRM System'
    ],
    'Electronics & Communication Engineering': [
        'IoT Weather Station', 'Signal Processing Tool', 'Embedded System',
        'Home Automation', 'RFID Attendance System', 'Wireless Communication Module',
        'Digital Signal Processor', 'Voice Recognition', 'Smart Security System'
    ],
    'Mechanical Engineering': [
        'CAD Design Project', 'Simulation Project', 'Manufacturing Process Optimization',
        'Thermal Analysis', 'Robotic Arm Design', 'Engine Modification',
        'Solar Water Heater', 'CNC Machine Project', '3D Printer Design'
    ],
    'Civil Engineering': [
        'Building Design', 'Bridge Design', 'Traffic Flow Analysis',
        'Water Supply System', 'Structural Analysis', 'Road Construction Planning',
        'Green Building Design', 'Earthquake Resistant Structure', 'Dam Design'
    ],
    'Electrical & Electronics Engineering': [
        'Power System Analysis', 'Smart Grid Project', 'Solar Panel Installation',
        'Motor Control System', 'PLC Based Automation', 'Energy Meter',
        'Battery Management System', 'Inverter Design', 'Transformer Design'
    ],
    'Others': [
        'Research Project', 'Case Study', 'Laboratory Experiment',
        'Data Analysis Project', 'Survey and Analysis', 'Prototype Development'
    ]
}


async def generate_demo_students(num_students: int = 1000, force: bool = False) -> None:
    """
    Generate demo students with realistic profiles.
    
    Args:
        num_students: Number of students to generate (default 1000)
        force: If True, delete existing demo students before regenerating
    """
    print(f"\n{'='*60}")
    print(f"Starting Demo Student Generation")
    print(f"{'='*60}\n")
    print(f"Target: {num_students} students")
    print(f"Force mode: {force}")
    print(f"Estimated time: 2-3 minutes\n")
    
    # Create async engine and session
    engine = create_async_engine(settings.SQLALCHEMY_DATABASE_URI, echo=False)
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        # Check for existing demo students
        result = await session.execute(
            select(func.count(Student.id))
            .where(Student.email.like('demo.student%'))
        )
        existing_count = result.scalar()
        
        if existing_count > 0:
            if force:
                print(f"Found {existing_count} existing demo students. Deleting...")
                # Delete existing demo students and their related data
                result = await session.execute(
                    select(Student.id)
                    .where(Student.email.like('demo.student%'))
                )
                student_ids = [row[0] for row in result.fetchall()]
                
                # Delete related data first
                from models.application import Application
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
                await session.commit()
                print(f"✓ Deleted {existing_count} demo students\n")
            else:
                print(f"⚠️  Found {existing_count} existing demo students.")
                print(f"Skipping generation to avoid uniqueness violations.")
                print(f"Use --force flag to delete and regenerate.\n")
                return
        # Query all colleges
        result = await session.execute(select(College.id, College.name, College.tier))
        colleges = result.fetchall()
        
        if not colleges:
            print("⚠️  No colleges found in database. Please run college seeder first.")
            return
        
        print(f"✓ Found {len(colleges)} colleges in database\n")
        
        # Track generated emails for uniqueness
        generated_emails = set()
        students_created = 0
        
        # Generate students in batches
        batch_size = 50
        for batch_num in range(0, num_students, batch_size):
            batch_students = []
            current_batch_size = min(batch_size, num_students - batch_num)
            
            for i in range(batch_num, batch_num + current_batch_size):
                # Generate unique email
                email = f"demo.student{i}@odisha.edu"
                while email in generated_emails:
                    email = f"demo.student{i}_{random.randint(1000, 9999)}@odisha.edu"
                generated_emails.add(email)
                
                # Generate student data
                first_name = fake.first_name()
                last_name = fake.last_name()
                
                # Select branch based on distribution
                branch = random.choices(
                    list(BRANCH_DISTRIBUTION.keys()),
                    weights=list(BRANCH_DISTRIBUTION.values())
                )[0]
                
                # Select year based on distribution
                year = random.choices(
                    list(YEAR_DISTRIBUTION.keys()),
                    weights=list(YEAR_DISTRIBUTION.values())
                )[0]
                
                # Generate CGPA from normal distribution
                cgpa = np.random.normal(7.2, 1.0)
                cgpa = round(max(5.0, min(10.0, cgpa)), 2)
                
                # Select college (weighted by tier - more tier-2 colleges)
                college_weights = [0.2 if c[2] == 'tier_1' else 0.5 if c[2] == 'tier_2' else 0.3 for c in colleges]
                college = random.choices(colleges, weights=college_weights)[0]
                
                # Create student record
                student = Student(
                    email=email,
                    password_hash=hash_password("Demo@123"),
                    first_name=first_name,
                    last_name=last_name,
                    college_id=college[0],
                    branch=branch,
                    year=year,
                    cgpa=cgpa,
                    phone=fake.phone_number()[:15],
                    github_url=f"https://github.com/{fake.user_name()}" if random.random() < 0.3 else None,
                    linkedin_url=f"https://linkedin.com/in/{fake.user_name()}" if random.random() < 0.5 else None,
                    is_active=True,
                    created_at=datetime.utcnow() - timedelta(days=random.randint(30, 365))
                )
                
                session.add(student)
                batch_students.append(student)
            
            # Flush to get student IDs
            await session.flush()
            
            # Generate skills, certifications, and projects for batch
            for student in batch_students:
                # Get branch-specific skills
                branch_skills = SKILLS_BY_BRANCH.get(student.branch, SKILLS_BY_BRANCH['Others'])
                
                # Determine skill count (power law distribution)
                skill_count = int(np.random.power(0.5) * 12) + 3  # 3-15 skills
                skill_count = min(skill_count, len(branch_skills) + len(COMMON_SKILLS))
                
                # Select skills (70% branch-specific, 30% soft skills)
                branch_skill_count = int(skill_count * 0.7)
                soft_skill_count = skill_count - branch_skill_count
                
                selected_branch_skills = random.sample(branch_skills, min(branch_skill_count, len(branch_skills)))
                selected_soft_skills = random.sample(COMMON_SKILLS, min(soft_skill_count, len(COMMON_SKILLS)))
                selected_skills = selected_branch_skills + selected_soft_skills
                
                # Create skill records
                for skill_name in selected_skills:
                    proficiency = int(np.random.normal(3, 1))
                    proficiency = max(1, min(5, proficiency))
                    
                    student_skill = StudentSkill(
                        student_id=student.id,
                        skill_name=skill_name,
                        proficiency_level=proficiency,
                        verified=random.random() < 0.2,
                        source=random.choices(
                            ['self_reported', 'resume_parsed', 'certification'],
                            weights=[0.7, 0.2, 0.1]
                        )[0],
                        years_of_experience=max(0, min(3, proficiency - 2))
                    )
                    session.add(student_skill)
                
                # Generate certifications (0-5, weighted distribution)
                cert_count = random.choices([0, 1, 2, 3, 4, 5], weights=[0.4, 0.3, 0.2, 0.07, 0.02, 0.01])[0]
                for _ in range(cert_count):
                    cert_type = random.choice(['Cloud', 'Programming', 'Soft Skills'])
                    
                    if cert_type == 'Cloud':
                        provider = random.choice(CERTIFICATION_PROVIDERS['Cloud'])
                        cert_name = f"{provider} Certified Professional"
                    elif cert_type == 'Programming':
                        provider = random.choice(CERTIFICATION_PROVIDERS['Programming'])
                        cert_name = f"{provider} {random.choice(['Java', 'Python', 'Full Stack'])} Certification"
                    else:
                        provider = random.choice(CERTIFICATION_PROVIDERS['Soft Skills'])
                        cert_name = f"{random.choice(['Leadership', 'Communication', 'Management'])} Course"
                    
                    issue_date = datetime.utcnow() - timedelta(days=random.randint(30, 730))
                    
                    certification = Certification(
                        student_id=student.id,
                        certification_name=cert_name,
                        issuing_organization=provider,
                        issue_date=issue_date,
                        expiry_date=issue_date + timedelta(days=1095) if random.random() < 0.3 else None,
                        credential_id=fake.bothify(text='????-####-????'),
                        verified=random.random() < 0.5
                    )
                    session.add(certification)
                
                # Generate projects (0-5, weighted distribution)
                project_count = random.choices([0, 1, 2, 3, 4, 5], weights=[0.3, 0.25, 0.25, 0.15, 0.04, 0.01])[0]
                project_templates = PROJECT_TEMPLATES.get(student.branch, PROJECT_TEMPLATES['Others'])
                
                for _ in range(min(project_count, len(project_templates))):
                    project_title = random.choice(project_templates)
                    tech_stack_size = random.randint(3, 5)
                    tech_stack = random.sample(selected_branch_skills, min(tech_stack_size, len(selected_branch_skills)))
                    
                    start_date = datetime.utcnow() - timedelta(days=random.randint(180, 730))
                    end_date = start_date + timedelta(days=random.randint(30, 180))
                    
                    project = Project(
                        student_id=student.id,
                        title=project_title,
                        description=fake.text(max_nb_chars=500),
                        tech_stack=', '.join(tech_stack),
                        github_url=f"https://github.com/{fake.user_name()}/{project_title.lower().replace(' ', '-')}" if random.random() < 0.6 else None,
                        live_url=f"https://{project_title.lower().replace(' ', '-')}.demo.com" if random.random() < 0.3 else None,
                        start_date=start_date,
                        end_date=end_date if random.random() < 0.8 else None,
                        is_featured=random.random() < 0.2
                    )
                    session.add(project)
                
                # Generate resume versions (0-2, weighted distribution: 40% none, 40% single, 20% multiple)
                resume_count = random.choices([0, 1, 2], weights=[0.4, 0.4, 0.2])[0]
                for resume_idx in range(resume_count):
                    is_primary = (resume_idx == 0)
                    version_name = 'Primary Resume' if is_primary else f'Resume v{resume_idx + 1}'
                    
                    # Generate ATS score (weighted towards mid-high)
                    ats_score = int(np.random.normal(75, 15))
                    ats_score = max(40, min(100, ats_score))
                    
                    resume_version = ResumeVersion(
                        student_id=student.id,
                        version_name=version_name,
                        file_url=f"https://s3.amazonaws.com/odisha/resumes/{email.split('@')[0]}_{resume_idx + 1}.pdf",
                        ats_score=ats_score,
                        is_primary=is_primary,
                        created_at=datetime.utcnow() - timedelta(days=random.randint(1, 120))
                    )
                    session.add(resume_version)
                
                students_created += 1
            
            # Commit batch
            await session.commit()
            
            # Progress logging
            if (batch_num + current_batch_size) % 100 == 0 or (batch_num + current_batch_size) == num_students:
                print(f"Generated {batch_num + current_batch_size}/{num_students} students...")
        
        print(f"\n✓ Successfully created {students_created} students")
        
        # Calculate statistics
        print(f"\n{'='*60}")
        print(f"Generation Statistics")
        print(f"{'='*60}\n")
        
        # Query for statistics
        result = await session.execute(
            select(func.avg(Student.cgpa), func.count(), Student.branch)
            .where(Student.email.like('demo.student%'))
            .group_by(Student.branch)
        )
        stats = result.fetchall()
        
        total_students = sum(s[1] for s in stats)
        avg_cgpa = sum(s[0] * s[1] for s in stats) / total_students if total_students > 0 else 0
        
        print(f"Total students: {total_students}")
        print(f"Average CGPA: {avg_cgpa:.2f}")
        print(f"\nBranch Distribution:")
        for stat in stats:
            print(f"  {stat[2]}: {stat[1]} students (avg CGPA: {stat[0]:.2f})")
        
        print(f"\n{'='*60}")
        print(f"Demo Student Generation Complete!")
        print(f"{'='*60}\n")
        print("Note: CRS scores will be calculated by the master seed script.")
        print("To calculate CRS now, run: python calculate_crs.py")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Generate demo students for O_Disha platform')
    parser.add_argument('--count', type=int, default=1000, help='Number of students to generate (default: 1000)')
    parser.add_argument('--force', action='store_true', help='Delete existing demo students before regenerating')
    
    args = parser.parse_args()
    
    asyncio.run(generate_demo_students(args.count, args.force))

