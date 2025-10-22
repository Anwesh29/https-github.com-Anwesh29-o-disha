"""
Resume Builder service for generating ATS-friendly resumes from student profiles.
"""

import logging
import os
from typing import Dict, List, Optional
from datetime import datetime

try:
    from weasyprint import HTML
    WEASYPRINT_AVAILABLE = True
except (ImportError, OSError) as e:
    HTML = None  # type: ignore
    WEASYPRINT_AVAILABLE = False
    logging.warning(f"WeasyPrint not available: {e}. Resume builder will use fallback mode.")

try:
    from jinja2 import Environment, FileSystemLoader, select_autoescape
    JINJA2_AVAILABLE = True
except ImportError:
    JINJA2_AVAILABLE = False
    logging.warning("Jinja2 not available. Resume builder will not work.")

from models.student import Student


logger = logging.getLogger(__name__)


class ResumeBuilder:
    """
    Service for building professional, ATS-friendly resumes from student profile data.
    
    Features:
    - HTML-based templates with Jinja2
    - PDF generation with WeasyPrint
    - Auto-population from student profile
    - Multiple template options (Modern, Classic, Minimal)
    - Customization support
    """
    
    # Template metadata
    TEMPLATES = {
        'modern': {
            'name': 'Modern',
            'description': 'Clean, ATS-friendly design with modern fonts and layout',
            'file': 'modern.html'
        },
        'classic': {
            'name': 'Classic',
            'description': 'Traditional format with serif fonts, ideal for formal roles',
            'file': 'classic.html'
        },
        'minimal': {
            'name': 'Minimal',
            'description': 'Ultra-clean, minimalist design for tech and startup roles',
            'file': 'minimal.html'
        }
    }
    
    def __init__(self):
        """Initialize resume builder with Jinja2 environment."""
        if not JINJA2_AVAILABLE or not WEASYPRINT_AVAILABLE:
            logger.error("Resume builder dependencies not available")
            self.jinja_env = None
            return
        
        # Setup Jinja2 environment
        template_dir = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            'templates',
            'resumes'
        )
        
        try:
            self.jinja_env = Environment(
                loader=FileSystemLoader(template_dir),
                autoescape=select_autoescape(['html', 'xml'])
            )
            logger.info(f"Jinja2 environment initialized with template directory: {template_dir}")
        except Exception as e:
            logger.error(f"Failed to initialize Jinja2 environment: {e}")
            self.jinja_env = None
    
    async def build_resume(
        self,
        student: Student,
        template_name: str = 'modern',
        customizations: Optional[Dict] = None
    ) -> bytes:
        """
        Build a resume PDF from student profile data.
        
        Args:
            student: Student model instance with complete profile
            template_name: Template to use (modern, classic, minimal)
            customizations: Optional customization dict (colors, sections, etc.)
            
        Returns:
            bytes: PDF file content
        """
        if not self.jinja_env:
            raise RuntimeError("Resume builder not properly initialized")
        
        if template_name not in self.TEMPLATES:
            raise ValueError(f"Unknown template: {template_name}. Available: {list(self.TEMPLATES.keys())}")
        
        logger.info(f"Building resume for student {student.id} with template {template_name}")
        
        # Extract and prepare student data
        student_data = self._extract_student_data(student)
        
        # Generate professional summary if needed
        if not student_data.get('summary') and customizations and customizations.get('auto_generate_summary', True):
            student_data['summary'] = self.generate_summary(student)
        
        # Apply customizations
        if customizations:
            student_data.update(customizations)
        
        # Load and render template
        template_file = self.TEMPLATES[template_name]['file']
        template = self.jinja_env.get_template(template_file)
        
        html_content = template.render(
            student=student_data,
            generated_date=datetime.now().strftime('%B %Y')
        )
        
        # Convert HTML to PDF using WeasyPrint
        try:
            pdf_bytes = HTML(string=html_content).write_pdf()
            logger.info(f"Successfully generated PDF resume ({len(pdf_bytes)} bytes)")
            return pdf_bytes
        except Exception as e:
            logger.error(f"Failed to generate PDF: {e}", exc_info=True)
            raise RuntimeError(f"PDF generation failed: {e}")
    
    def _extract_student_data(self, student: Student) -> Dict:
        """
        Extract and format student data for template rendering.
        
        Args:
            student: Student model instance
            
        Returns:
            dict: Formatted student data for template
        """
        # Basic information
        data = {
            'first_name': student.first_name,
            'last_name': student.last_name,
            'email': student.email,
            'phone': student.phone or '',
            'location': student.college.city if student.college else '',
            'github_url': student.github_url or '',
            'linkedin_url': student.linkedin_url or ''
        }
        
        # Education
        if student.college:
            data['education'] = {
                'degree': f"Bachelor of Technology in {student.branch}",
                'college': student.college.name,
                'location': student.college.city,
                'year': student.year,
                'cgpa': student.cgpa,
                'graduation_year': self._calculate_graduation_year(student.year)
            }
        else:
            data['education'] = None
        
        # Skills - grouped by category
        skills_by_category = {}
        if student.skills:
            for skill in student.skills:
                category = skill.category or 'other'
                if category not in skills_by_category:
                    skills_by_category[category] = []
                skills_by_category[category].append({
                    'name': skill.skill_name,
                    'proficiency': skill.proficiency_level or 0
                })
        
        # Sort skills by proficiency within each category
        for category in skills_by_category:
            skills_by_category[category].sort(key=lambda x: x['proficiency'], reverse=True)
        
        data['skills'] = skills_by_category
        
        # Projects (treated as experience for students)
        projects = []
        if student.projects:
            for project in student.projects[:5]:  # Top 5 projects
                projects.append({
                    'title': project.title,
                    'description': project.description,
                    'technologies': project.technologies_used or '',
                    'start_date': project.start_date.strftime('%b %Y') if project.start_date else '',
                    'end_date': project.end_date.strftime('%b %Y') if project.end_date else 'Present',
                    'github_url': project.github_url or '',
                    'live_url': project.live_url or ''
                })
        
        data['projects'] = projects
        
        # Certifications
        certifications = []
        if student.certifications:
            for cert in student.certifications:
                certifications.append({
                    'name': cert.certification_name,
                    'issuer': cert.issuing_organization or '',
                    'date': cert.issue_date.strftime('%b %Y') if cert.issue_date else '',
                    'credential_id': cert.credential_id or '',
                    'url': cert.credential_url or ''
                })
        
        data['certifications'] = certifications
        
        # Career interests (for summary)
        interests = []
        if student.career_interests:
            interests = [interest.job_role for interest in student.career_interests[:3]]
        data['career_interests'] = interests
        
        # CRS score (if available)
        if student.crs_history and len(student.crs_history) > 0:
            data['crs_score'] = student.crs_history[0].overall_score
        else:
            data['crs_score'] = None
        
        return data
    
    def generate_summary(self, student: Student) -> str:
        """
        Auto-generate professional summary based on student profile.
        
        Args:
            student: Student model instance
            
        Returns:
            str: 3-4 sentence professional summary
        """
        # Build summary components
        intro = f"{self._get_year_descriptor(student.year)} {student.branch} student"
        
        # Top skills
        top_skills = []
        if student.skills:
            sorted_skills = sorted(student.skills, key=lambda s: s.proficiency_level or 0, reverse=True)
            top_skills = [s.skill_name for s in sorted_skills[:5]]
        
        skills_text = f"with strong proficiency in {', '.join(top_skills[:3])}" if top_skills else ""
        
        # Project experience
        project_count = len(student.projects) if student.projects else 0
        projects_text = f"Demonstrated ability through {project_count} projects" if project_count > 0 else ""
        
        # Career interests
        interests_text = ""
        if student.career_interests and len(student.career_interests) > 0:
            primary_interest = student.career_interests[0].job_role
            interests_text = f"Seeking {primary_interest} opportunities"
        
        # CRS-based descriptor
        descriptor = "Highly motivated"
        if student.crs_history and len(student.crs_history) > 0:
            crs = student.crs_history[0].overall_score
            if crs >= 80:
                descriptor = "High-achieving"
            elif crs >= 60:
                descriptor = "Skilled"
            else:
                descriptor = "Aspiring"
        
        # Combine into 3-4 sentences
        summary_parts = [
            f"{descriptor} {intro} {skills_text}.",
            f"{projects_text}." if projects_text else "",
            f"{interests_text} to leverage technical skills and contribute to innovative solutions." if interests_text else "Eager to contribute to innovative projects and grow professionally."
        ]
        
        summary = " ".join([part for part in summary_parts if part])
        return summary
    
    def get_available_templates(self) -> List[Dict]:
        """
        Get list of available resume templates.
        
        Returns:
            list: Template metadata dicts
        """
        templates = []
        for template_id, metadata in self.TEMPLATES.items():
            templates.append({
                'id': template_id,
                'name': metadata['name'],
                'description': metadata['description'],
                'preview_image_url': f'/static/resume-templates/{template_id}-preview.png'
            })
        return templates
    
    def validate_template_data(self, student: Student) -> Dict:
        """
        Validate that student has minimum required data for resume generation.
        
        Args:
            student: Student model instance
            
        Returns:
            dict: {is_valid: bool, missing_fields: List[str], warnings: List[str]}
        """
        missing_fields = []
        warnings = []
        
        # Required fields
        if not student.first_name or not student.last_name:
            missing_fields.append("Full name")
        if not student.email:
            missing_fields.append("Email address")
        if not student.branch:
            missing_fields.append("Branch/Major")
        if not student.year:
            missing_fields.append("Current year")
        
        # Recommended fields
        if not student.skills or len(student.skills) < 3:
            warnings.append("Add at least 3 skills for a strong resume")
        if not student.projects or len(student.projects) < 1:
            warnings.append("Add at least 1 project to showcase your work")
        if not student.phone:
            warnings.append("Add phone number for better contact options")
        if not student.certifications or len(student.certifications) < 1:
            warnings.append("Add certifications to strengthen your profile")
        
        return {
            'is_valid': len(missing_fields) == 0,
            'missing_fields': missing_fields,
            'warnings': warnings
        }
    
    def _get_year_descriptor(self, year: int) -> str:
        """Get year descriptor (Final year, Third year, etc.)."""
        year_map = {
            1: "First year",
            2: "Second year",
            3: "Third year",
            4: "Final year"
        }
        return year_map.get(year, f"Year {year}")
    
    def _calculate_graduation_year(self, current_year: int) -> int:
        """Calculate expected graduation year."""
        current_date = datetime.now()
        years_remaining = 5 - current_year  # Assuming 4-year program
        
        # If past June, add extra year
        if current_date.month > 6:
            return current_date.year + years_remaining
        else:
            return current_date.year + years_remaining - 1

