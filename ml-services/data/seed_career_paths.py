"""
Script to seed initial career path catalog into database.
"""

import asyncio
import sys
import os

# Add backend to path
# Get ml-services/data -> ml-services -> O_Disha -> backend
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'backend'))

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from models.career_path import CareerPath
from config import settings
import logging


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Career paths data
CAREER_PATHS = [
    {
        "name": "Full Stack Developer",
        "category": "Software Development",
        "description": "Design and develop complete web applications including frontend and backend",
        "required_skills": ["JavaScript", "React", "Node.js", "MongoDB", "REST API"],
        "preferred_skills": ["TypeScript", "Docker", "AWS", "GraphQL"],
        "min_cgpa": 6.5,
        "relevant_branches": ["CSE", "IT"],
        "avg_salary_min": 4,
        "avg_salary_max": 8,
        "job_count_estimate": 5000,
        "growth_rate": "high"
    },
    {
        "name": "Data Analyst",
        "category": "Data Science",
        "description": "Analyze data to provide actionable insights for business decisions",
        "required_skills": ["Python", "SQL", "Excel", "Statistics"],
        "preferred_skills": ["Tableau", "Power BI", "R"],
        "min_cgpa": 6.0,
        "relevant_branches": ["CSE", "IT", "ECE"],
        "avg_salary_min": 3.5,
        "avg_salary_max": 6.5,
        "job_count_estimate": 3500,
        "growth_rate": "high"
    },
    {
        "name": "Backend Engineer",
        "category": "Software Development",
        "description": "Build and maintain server-side applications and APIs",
        "required_skills": ["Java", "Spring Boot", "MySQL", "REST API"],
        "preferred_skills": ["Microservices", "Kafka", "Redis", "Docker"],
        "min_cgpa": 6.5,
        "relevant_branches": ["CSE", "IT"],
        "avg_salary_min": 4,
        "avg_salary_max": 9,
        "job_count_estimate": 4500,
        "growth_rate": "high"
    },
    {
        "name": "Frontend Developer",
        "category": "Software Development",
        "description": "Create responsive and interactive user interfaces for web applications",
        "required_skills": ["HTML", "CSS", "JavaScript", "React"],
        "preferred_skills": ["TypeScript", "Next.js", "Tailwind CSS", "Redux"],
        "min_cgpa": 6.0,
        "relevant_branches": ["CSE", "IT"],
        "avg_salary_min": 3.5,
        "avg_salary_max": 7,
        "job_count_estimate": 4000,
        "growth_rate": "high"
    },
    {
        "name": "DevOps Engineer",
        "category": "Infrastructure",
        "description": "Manage infrastructure, deployment pipelines, and cloud resources",
        "required_skills": ["Linux", "Docker", "Kubernetes", "CI/CD"],
        "preferred_skills": ["AWS", "Terraform", "Ansible", "Jenkins"],
        "min_cgpa": 6.5,
        "relevant_branches": ["CSE", "IT"],
        "avg_salary_min": 4.5,
        "avg_salary_max": 10,
        "job_count_estimate": 3000,
        "growth_rate": "high"
    },
    {
        "name": "Mobile App Developer",
        "category": "Software Development",
        "description": "Develop mobile applications for iOS and Android platforms",
        "required_skills": ["React Native", "JavaScript"],
        "preferred_skills": ["Flutter", "iOS", "Android", "Firebase"],
        "min_cgpa": 6.0,
        "relevant_branches": ["CSE", "IT"],
        "avg_salary_min": 3.5,
        "avg_salary_max": 7.5,
        "job_count_estimate": 3500,
        "growth_rate": "high"
    },
    {
        "name": "Machine Learning Engineer",
        "category": "Data Science",
        "description": "Build and deploy machine learning models for production systems",
        "required_skills": ["Python", "Machine Learning", "TensorFlow", "PyTorch"],
        "preferred_skills": ["Deep Learning", "MLOps", "AWS", "Docker"],
        "min_cgpa": 7.0,
        "relevant_branches": ["CSE", "IT", "ECE"],
        "avg_salary_min": 5,
        "avg_salary_max": 12,
        "job_count_estimate": 2500,
        "growth_rate": "very high"
    },
    {
        "name": "Data Scientist",
        "category": "Data Science",
        "description": "Extract insights from complex datasets using advanced analytics and ML",
        "required_skills": ["Python", "Statistics", "Machine Learning", "SQL"],
        "preferred_skills": ["Deep Learning", "Big Data", "Spark", "NLP"],
        "min_cgpa": 7.5,
        "relevant_branches": ["CSE", "IT", "Mathematics"],
        "avg_salary_min": 6,
        "avg_salary_max": 15,
        "job_count_estimate": 2000,
        "growth_rate": "very high"
    },
    {
        "name": "QA Engineer",
        "category": "Software Testing",
        "description": "Test software applications to ensure quality and reliability",
        "required_skills": ["Testing", "Selenium", "Java"],
        "preferred_skills": ["Test Automation", "API Testing", "Performance Testing"],
        "min_cgpa": 6.0,
        "relevant_branches": ["CSE", "IT"],
        "avg_salary_min": 3,
        "avg_salary_max": 6,
        "job_count_estimate": 3000,
        "growth_rate": "medium"
    },
    {
        "name": "Product Manager",
        "category": "Product Management",
        "description": "Define product vision and strategy, coordinate development teams",
        "required_skills": ["Product Management", "Agile", "Communication"],
        "preferred_skills": ["SQL", "Analytics", "UX Design", "Technical Writing"],
        "min_cgpa": 7.0,
        "relevant_branches": ["CSE", "IT", "Management"],
        "avg_salary_min": 6,
        "avg_salary_max": 15,
        "job_count_estimate": 1500,
        "growth_rate": "high"
    },
    {
        "name": "UI/UX Designer",
        "category": "Design",
        "description": "Design user interfaces and experiences for digital products",
        "required_skills": ["Figma", "Adobe XD", "User Research"],
        "preferred_skills": ["HTML", "CSS", "Prototyping", "Wireframing"],
        "min_cgpa": 6.0,
        "relevant_branches": ["CSE", "IT", "Design"],
        "avg_salary_min": 3.5,
        "avg_salary_max": 8,
        "job_count_estimate": 2500,
        "growth_rate": "high"
    },
    {
        "name": "Cloud Architect",
        "category": "Infrastructure",
        "description": "Design and manage cloud infrastructure and solutions",
        "required_skills": ["AWS", "Azure", "Cloud Architecture"],
        "preferred_skills": ["GCP", "Terraform", "Security", "Networking"],
        "min_cgpa": 7.0,
        "relevant_branches": ["CSE", "IT"],
        "avg_salary_min": 7,
        "avg_salary_max": 18,
        "job_count_estimate": 1500,
        "growth_rate": "very high"
    },
    {
        "name": "Cybersecurity Analyst",
        "category": "Security",
        "description": "Protect systems and networks from security threats",
        "required_skills": ["Network Security", "Ethical Hacking", "Linux"],
        "preferred_skills": ["Penetration Testing", "SIEM", "Firewall", "Cryptography"],
        "min_cgpa": 6.5,
        "relevant_branches": ["CSE", "IT", "ECE"],
        "avg_salary_min": 4,
        "avg_salary_max": 10,
        "job_count_estimate": 2000,
        "growth_rate": "very high"
    },
    {
        "name": "Business Analyst",
        "category": "Business",
        "description": "Bridge business needs with technical solutions",
        "required_skills": ["SQL", "Excel", "Business Analysis"],
        "preferred_skills": ["Tableau", "Python", "Requirements Gathering"],
        "min_cgpa": 6.0,
        "relevant_branches": ["CSE", "IT", "Management"],
        "avg_salary_min": 3.5,
        "avg_salary_max": 7,
        "job_count_estimate": 3000,
        "growth_rate": "medium"
    },
    {
        "name": "Blockchain Developer",
        "category": "Emerging Technologies",
        "description": "Develop decentralized applications and smart contracts",
        "required_skills": ["Solidity", "Ethereum", "Blockchain"],
        "preferred_skills": ["Web3", "Smart Contracts", "Cryptography"],
        "min_cgpa": 7.0,
        "relevant_branches": ["CSE", "IT"],
        "avg_salary_min": 5,
        "avg_salary_max": 12,
        "job_count_estimate": 800,
        "growth_rate": "very high"
    },
    {
        "name": "Game Developer",
        "category": "Gaming",
        "description": "Create video games for various platforms",
        "required_skills": ["Unity", "C#", "Game Design"],
        "preferred_skills": ["Unreal Engine", "3D Modeling", "AI"],
        "min_cgpa": 6.0,
        "relevant_branches": ["CSE", "IT"],
        "avg_salary_min": 3.5,
        "avg_salary_max": 8,
        "job_count_estimate": 1200,
        "growth_rate": "high"
    },
    {
        "name": "Site Reliability Engineer",
        "category": "Infrastructure",
        "description": "Ensure reliability and performance of production systems",
        "required_skills": ["Linux", "Python", "Monitoring", "Docker"],
        "preferred_skills": ["Kubernetes", "Terraform", "Observability"],
        "min_cgpa": 6.5,
        "relevant_branches": ["CSE", "IT"],
        "avg_salary_min": 5,
        "avg_salary_max": 11,
        "job_count_estimate": 1800,
        "growth_rate": "high"
    },
    {
        "name": "AI Research Engineer",
        "category": "Research",
        "description": "Research and develop cutting-edge AI algorithms",
        "required_skills": ["Python", "Deep Learning", "Research", "PyTorch"],
        "preferred_skills": ["NLP", "Computer Vision", "Reinforcement Learning"],
        "min_cgpa": 8.0,
        "relevant_branches": ["CSE", "IT"],
        "avg_salary_min": 7,
        "avg_salary_max": 20,
        "job_count_estimate": 500,
        "growth_rate": "very high"
    },
    {
        "name": "Technical Writer",
        "category": "Content",
        "description": "Create technical documentation and user guides",
        "required_skills": ["Technical Writing", "Documentation", "Communication"],
        "preferred_skills": ["Markdown", "API Documentation", "HTML"],
        "min_cgpa": 6.0,
        "relevant_branches": ["CSE", "IT", "English"],
        "avg_salary_min": 3,
        "avg_salary_max": 6,
        "job_count_estimate": 1500,
        "growth_rate": "medium"
    },
    {
        "name": "IoT Engineer",
        "category": "Emerging Technologies",
        "description": "Develop Internet of Things solutions and embedded systems",
        "required_skills": ["Embedded Systems", "C", "Sensors", "IoT"],
        "preferred_skills": ["Arduino", "Raspberry Pi", "MQTT", "Cloud"],
        "min_cgpa": 6.5,
        "relevant_branches": ["CSE", "ECE", "EEE"],
        "avg_salary_min": 3.5,
        "avg_salary_max": 8,
        "job_count_estimate": 1500,
        "growth_rate": "high"
    }
]


async def seed_career_paths():
    """Seed career paths into database"""
    logger.info("Starting career paths seeding...")
    
    # Create async engine and session
    engine = create_async_engine(settings.get_async_database_url())
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    
    async with session_factory() as session:
        try:
            # Check if career paths already exist
            from sqlalchemy import select
            result = await session.execute(select(CareerPath))
            existing_count = len(result.scalars().all())
            
            if existing_count > 0:
                logger.warning(f"Found {existing_count} existing career paths. Skipping seed.")
                return
            
            # Add all career paths
            for cp_data in CAREER_PATHS:
                career_path = CareerPath(**cp_data)
                session.add(career_path)
            
            await session.commit()
            logger.info(f"Successfully seeded {len(CAREER_PATHS)} career paths")
            
        except Exception as e:
            logger.error(f"Error seeding career paths: {e}")
            await session.rollback()
            raise
        finally:
            await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed_career_paths())

