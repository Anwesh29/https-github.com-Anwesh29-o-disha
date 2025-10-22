"""
CoverLetterGenerator service for AI-assisted cover letter generation using GPT-4.
"""

import logging
from typing import Optional

try:
    import openai
    from openai import AsyncOpenAI
except ImportError:
    logging.warning("OpenAI package not installed. Cover letter generation will use fallback templates.")
    openai = None
    AsyncOpenAI = None

from config import settings


logger = logging.getLogger(__name__)


class CoverLetterGenerator:
    """Service for generating personalized cover letters using AI."""
    
    def __init__(self):
        """Initialize the cover letter generator with OpenAI client."""
        if AsyncOpenAI and settings.OPENAI_API_KEY:
            self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
            self.model = settings.OPENAI_MODEL
            self.max_tokens = settings.OPENAI_MAX_TOKENS
        else:
            self.client = None
            logger.warning("OpenAI client not initialized. Using fallback template generation.")
    
    async def generate_cover_letter(
        self, 
        student, 
        job, 
        custom_notes: Optional[str] = None
    ) -> str:
        """
        Generate a personalized cover letter for a job application.
        
        Args:
            student: Student model instance with profile data
            job: Job model instance with job details
            custom_notes: Additional notes from student for personalization
            
        Returns:
            str: Generated cover letter text
        """
        try:
            # If OpenAI client is available, use AI generation
            if self.client:
                return await self._generate_ai_cover_letter(student, job, custom_notes)
            else:
                # Fallback to template-based generation
                return self.generate_template_cover_letter(student, job)
        except Exception as e:
            logger.error(f"Error generating cover letter: {str(e)}")
            # Fallback to template on error
            return self.generate_template_cover_letter(student, job)
    
    async def _generate_ai_cover_letter(
        self, 
        student, 
        job, 
        custom_notes: Optional[str]
    ) -> str:
        """Generate cover letter using OpenAI GPT-4."""
        # Build student context
        student_context = self._build_student_context(student)
        
        # Build job context
        job_context = self._build_job_context(job)
        
        # Create system prompt
        system_prompt = """You are a professional career counselor helping students write compelling cover letters. 
Your task is to write a personalized, professional cover letter that:
1. Highlights the student's relevant skills and experiences
2. Shows enthusiasm for the position and company
3. Demonstrates how the student's background matches the job requirements
4. Is concise, professional, and engaging (300-400 words)
5. Uses a professional but friendly tone suitable for Indian job market

Do not include the date, addresses, or "Dear Hiring Manager" salutation - just the body of the letter.
"""
        
        # Create user prompt
        user_prompt = f"""Write a cover letter for this job application:

STUDENT PROFILE:
{student_context}

JOB DETAILS:
{job_context}"""
        
        if custom_notes:
            user_prompt += f"\n\nSTUDENT'S ADDITIONAL NOTES:\n{custom_notes}"
        
        user_prompt += "\n\nWrite a compelling cover letter highlighting the student's relevant qualifications for this position."
        
        # Call OpenAI API (async)
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=self.max_tokens
            )
            
            cover_letter = response.choices[0].message.content.strip()
            return cover_letter
            
        except Exception as e:
            logger.error(f"OpenAI API error: {str(e)}")
            raise
    
    def _build_student_context(self, student) -> str:
        """Build context string from student profile."""
        context_parts = []
        
        # Basic info
        context_parts.append(f"Name: {student.first_name} {student.last_name}")
        context_parts.append(f"Education: {student.branch}, Year {student.year}")
        
        if student.college:
            context_parts.append(f"College: {student.college.name}")
        
        if student.cgpa:
            context_parts.append(f"CGPA: {student.cgpa}")
        
        # Skills (top 5 by proficiency)
        if student.skills:
            top_skills = sorted(student.skills, key=lambda s: s.proficiency_level or 0, reverse=True)[:5]
            skills_str = ", ".join([s.skill_name for s in top_skills])
            context_parts.append(f"Key Skills: {skills_str}")
        
        # Recent projects (top 3)
        if student.projects:
            context_parts.append("\nRecent Projects:")
            for project in student.projects[:3]:
                tech_stack = project.tech_stack or "Various technologies"
                context_parts.append(f"- {project.title}: {tech_stack}")
        
        # Certifications
        if student.certifications:
            cert_names = [cert.name for cert in student.certifications[:3]]
            context_parts.append(f"\nCertifications: {', '.join(cert_names)}")
        
        return "\n".join(context_parts)
    
    def _build_job_context(self, job) -> str:
        """Build context string from job details."""
        context_parts = []
        
        # Basic job info
        if job.employer and job.employer.company_name:
            context_parts.append(f"Company: {job.employer.company_name}")
        
        context_parts.append(f"Position: {job.title}")
        context_parts.append(f"Job Type: {job.job_type}")
        
        if job.location:
            context_parts.append(f"Location: {job.location}")
        
        # Job description (truncated)
        description_preview = job.description[:500] if len(job.description) > 500 else job.description
        context_parts.append(f"\nJob Description: {description_preview}...")
        
        # Required skills
        if job.skills:
            required_skills = [s.skill_name for s in job.skills if s.importance == "required"]
            if required_skills:
                context_parts.append(f"\nRequired Skills: {', '.join(required_skills[:5])}")
        
        return "\n".join(context_parts)
    
    def generate_template_cover_letter(self, student, job) -> str:
        """
        Generate a basic cover letter using templates (fallback).
        
        Args:
            student: Student model instance
            job: Job model instance
            
        Returns:
            str: Template-based cover letter
        """
        company_name = job.employer.company_name if job.employer else "your esteemed organization"
        
        # Get top skills
        top_skills = []
        if student.skills:
            top_skills = [s.skill_name for s in sorted(student.skills, key=lambda s: s.proficiency_level or 0, reverse=True)[:3]]
        
        skills_str = ", ".join(top_skills) if top_skills else "various technical skills"
        
        # Get a project for mention
        project_mention = ""
        if student.projects:
            project = student.projects[0]
            project_mention = f"\n\nDuring my academic journey, I developed a project titled '{project.title}' using {project.tech_stack or 'modern technologies'}, which gave me hands-on experience in software development and problem-solving."
        
        cover_letter = f"""I am writing to express my strong interest in the {job.title} position at {company_name}. As a {student.branch} student in year {student.year} at {student.college.name if student.college else 'my institution'}, I am excited about the opportunity to contribute to your team.

My technical skills include {skills_str}, which align well with the requirements for this role. I have maintained a CGPA of {student.cgpa if student.cgpa else 'strong academic performance'}, demonstrating my commitment to excellence and continuous learning.{project_mention}

I am particularly drawn to this opportunity because it aligns with my career goals and offers the chance to work on challenging projects. I am confident that my technical skills, combined with my enthusiasm and dedication, make me a strong candidate for this position.

I am eager to bring my skills and passion to {company_name} and contribute to your team's success. I look forward to the opportunity to discuss how I can add value to your organization.

Thank you for considering my application. I am available for an interview at your convenience.

Sincerely,
{student.first_name} {student.last_name}"""
        
        return cover_letter


# Singleton instance
cover_letter_generator = CoverLetterGenerator()

