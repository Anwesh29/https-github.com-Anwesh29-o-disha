"""Career Readiness Score calculation service"""
import logging
from typing import Dict, List, Tuple, Any
from datetime import datetime, timedelta
from models import Student


logger = logging.getLogger(__name__)


class CRSCalculator:
    """Calculator for Career Readiness Score with weighted components"""
    
    # Component weights (must sum to 100)
    TECHNICAL_SKILLS_WEIGHT = 35
    ACADEMIC_WEIGHT = 20
    SOFT_SKILLS_WEIGHT = 15
    INDUSTRY_ALIGNMENT_WEIGHT = 15
    PROFILE_QUALITY_WEIGHT = 15
    
    def calculate_crs(self, student: Student) -> Dict[str, Any]:
        """
        Calculate overall Career Readiness Score for a student
        
        Args:
            student: Student model instance with relationships loaded
            
        Returns:
            Dictionary with overall_score, component scores, and breakdown
        """
        # Calculate each component
        tech_score, tech_breakdown = self._calculate_technical_skills(student)
        academic_score, academic_breakdown = self._calculate_academic(student)
        soft_score, soft_breakdown = self._calculate_soft_skills(student)
        industry_score, industry_breakdown = self._calculate_industry_alignment(student)
        profile_score, profile_breakdown = self._calculate_profile_quality(student)
        
        # Calculate overall score
        overall_score = int(round(
            tech_score + academic_score + soft_score + industry_score + profile_score
        ))
        
        # Generate detailed breakdown
        breakdown = {
            "technical_skills": tech_breakdown,
            "academic": academic_breakdown,
            "soft_skills": soft_breakdown,
            "industry_alignment": industry_breakdown,
            "profile_quality": profile_breakdown,
        }
        
        return {
            "overall_score": overall_score,
            "technical_skills_score": round(tech_score, 2),
            "academic_score": round(academic_score, 2),
            "soft_skills_score": round(soft_score, 2),
            "industry_alignment_score": round(industry_score, 2),
            "profile_quality_score": round(profile_score, 2),
            "breakdown": breakdown,
            "calculated_at": datetime.utcnow(),
        }
    
    def _calculate_technical_skills(self, student: Student) -> Tuple[float, Dict]:
        """
        Calculate technical skills score (0-35 points)
        
        Factors:
        - Skill count (40% of component)
        - Average proficiency (30% of component)
        - Verified skills (20% of component)
        - Skills with experience (10% of component)
        """
        if not student.skills:
            return 0.0, {
                "metrics": {
                    "skill_count": 0,
                    "avg_proficiency": 0,
                    "verified_count": 0,
                    "experience_count": 0,
                },
                "explanation": "No skills added yet. Add technical skills to improve your score.",
                "suggestions": [
                    "Add at least 10-15 relevant technical skills",
                    "Rate your proficiency honestly (1-5 scale)",
                    "Get skills verified through projects or certifications",
                    "Document your years of experience with each skill"
                ]
            }
        
        skill_count = len(student.skills)
        avg_proficiency = sum(skill.proficiency_level for skill in student.skills) / skill_count
        verified_count = sum(1 for skill in student.skills if skill.verified)
        experience_count = sum(1 for skill in student.skills if skill.years_of_experience and skill.years_of_experience > 0)
        
        # Scoring logic
        skill_count_score = min(skill_count / 20 * 40, 40)  # Max 40% for 20+ skills
        proficiency_score = (avg_proficiency / 5) * 30  # Max 30% for avg proficiency of 5
        verification_score = (verified_count / max(skill_count, 1)) * 20  # Max 20% for all verified
        experience_score = (experience_count / max(skill_count, 1)) * 10  # Max 10% for all with experience
        
        # Normalize to 0-35 range
        component_score = (skill_count_score + proficiency_score + verification_score + experience_score) / 100 * self.TECHNICAL_SKILLS_WEIGHT
        
        # Generate suggestions
        suggestions = []
        if skill_count < 15:
            suggestions.append(f"Add {15 - skill_count} more skills to reach recommended minimum")
        if avg_proficiency < 3.5:
            suggestions.append("Work on improving proficiency levels through practice and projects")
        if verified_count < skill_count / 2:
            suggestions.append("Get more skills verified through certifications or project work")
        if experience_count < skill_count / 2:
            suggestions.append("Document your practical experience with each skill")
        
        explanation = f"You have {skill_count} skills with an average proficiency of {avg_proficiency:.1f}/5. "
        explanation += f"{verified_count} skills are verified and {experience_count} have documented experience."
        
        return component_score, {
            "metrics": {
                "skill_count": skill_count,
                "avg_proficiency": round(avg_proficiency, 2),
                "verified_count": verified_count,
                "experience_count": experience_count,
            },
            "explanation": explanation,
            "suggestions": suggestions if suggestions else ["Great job! Keep your skills updated."]
        }
    
    def _calculate_academic(self, student: Student) -> Tuple[float, Dict]:
        """
        Calculate academic score (0-20 points)
        
        Factors:
        - CGPA (70% of component)
        - Branch relevance (30% of component)
        """
        cgpa = student.cgpa or 0
        branch = (student.branch or "").upper()
        
        # High-demand branches
        high_demand_branches = ["CSE", "IT", "ECE", "COMPUTER SCIENCE", "INFORMATION TECHNOLOGY", "ELECTRONICS"]
        is_high_demand = any(b in branch for b in high_demand_branches)
        
        # Scoring logic
        cgpa_score = (cgpa / 10) * 70  # Max 70% from CGPA
        branch_score = 30 if is_high_demand else 15  # 30% for high-demand, 15% for others
        
        # Normalize to 0-20 range
        component_score = (cgpa_score + branch_score) / 100 * self.ACADEMIC_WEIGHT
        
        cgpa_percentage = (cgpa / 10) * 100 if cgpa else 0
        
        suggestions = []
        if cgpa < 7.0:
            suggestions.append("Focus on improving your CGPA through consistent academic performance")
        elif cgpa < 8.5:
            suggestions.append("Aim for a CGPA above 8.5 to strengthen your academic profile")
        
        if not is_high_demand:
            suggestions.append("Complement your branch with in-demand technical skills")
        
        explanation = f"Your CGPA is {cgpa:.2f}/10 ({cgpa_percentage:.0f}%). "
        explanation += f"Your branch is {student.branch}."
        
        return component_score, {
            "metrics": {
                "cgpa": cgpa,
                "branch": student.branch,
                "cgpa_percentage": round(cgpa_percentage, 1),
                "is_high_demand_branch": is_high_demand,
            },
            "explanation": explanation,
            "suggestions": suggestions if suggestions else ["Excellent academic performance!"]
        }
    
    def _calculate_soft_skills(self, student: Student) -> Tuple[float, Dict]:
        """
        Calculate soft skills score (0-15 points)
        
        Factors:
        - Certification count (50% of component)
        - Soft skill certifications (30% of component)
        - Team project participation (20% of component)
        """
        cert_count = len(student.certifications) if student.certifications else 0
        
        # Identify soft skill certifications
        soft_skill_keywords = ["communication", "leadership", "management", "teamwork", "agile", "scrum", "presentation"]
        soft_skill_certs = 0
        if student.certifications:
            for cert in student.certifications:
                cert_name_lower = ((getattr(cert, "certification_name", None)) or "").lower()
                if any(keyword in cert_name_lower for keyword in soft_skill_keywords):
                    soft_skill_certs += 1
        
        # Check for team projects
        team_projects = 0
        if student.projects:
            team_projects = sum(1 for project in student.projects if project.team_size and project.team_size > 1)
        
        # Scoring logic
        cert_score = min(cert_count / 5 * 50, 50)  # Max 50% for 5+ certifications
        soft_cert_score = min(soft_skill_certs * 10, 30)  # Max 30% for 3+ soft skill certs
        team_score = 20 if team_projects > 0 else 0  # 20% if participated in team projects
        
        # Normalize to 0-15 range
        component_score = (cert_score + soft_cert_score + team_score) / 100 * self.SOFT_SKILLS_WEIGHT
        
        suggestions = []
        if cert_count < 3:
            suggestions.append("Earn certifications to demonstrate continuous learning")
        if soft_skill_certs == 0:
            suggestions.append("Consider certifications in leadership, communication, or project management")
        if team_projects == 0:
            suggestions.append("Participate in team projects to develop collaboration skills")
        
        explanation = f"You have {cert_count} certifications, including {soft_skill_certs} focused on soft skills. "
        explanation += f"You have worked on {team_projects} team projects."
        
        return component_score, {
            "metrics": {
                "certification_count": cert_count,
                "soft_skill_certs": soft_skill_certs,
                "team_projects": team_projects,
            },
            "explanation": explanation,
            "suggestions": suggestions if suggestions else ["Strong soft skills profile!"]
        }
    
    def _calculate_industry_alignment(self, student: Student) -> Tuple[float, Dict]:
        """
        Calculate industry alignment score (0-15 points)
        
        Factors:
        - Project count (40% of component)
        - GitHub presence (20% of component)
        - LinkedIn presence (10% of component)
        - Recent/ongoing projects (30% of component)
        """
        project_count = len(student.projects) if student.projects else 0
        has_github = bool(student.github_url)
        has_linkedin = bool(student.linkedin_url)
        
        # Count recent projects (within last 12 months or ongoing)
        recent_projects = 0
        if student.projects:
            cutoff_date = datetime.utcnow() - timedelta(days=365)
            for project in student.projects:
                if not project.end_date:  # Ongoing project
                    recent_projects += 1
                elif project.end_date >= cutoff_date:
                    recent_projects += 1
        
        # Scoring logic
        project_score = min(project_count / 5 * 40, 40)  # Max 40% for 5+ projects
        github_score = 20 if has_github else 0
        linkedin_score = 10 if has_linkedin else 0
        recent_score = min(recent_projects * 10, 30)  # Max 30% for 3+ recent projects
        
        # Normalize to 0-15 range
        component_score = (project_score + github_score + linkedin_score + recent_score) / 100 * self.INDUSTRY_ALIGNMENT_WEIGHT
        
        suggestions = []
        if project_count < 3:
            suggestions.append("Build more projects to showcase your skills")
        if not has_github:
            suggestions.append("Create a GitHub profile and upload your projects")
        if not has_linkedin:
            suggestions.append("Create a LinkedIn profile to network with professionals")
        if recent_projects < 2:
            suggestions.append("Work on recent or ongoing projects to show current engagement")
        
        explanation = f"You have {project_count} projects, with {recent_projects} being recent or ongoing. "
        explanation += f"GitHub profile: {'Yes' if has_github else 'No'}. LinkedIn profile: {'Yes' if has_linkedin else 'No'}."
        
        return component_score, {
            "metrics": {
                "project_count": project_count,
                "has_github": has_github,
                "has_linkedin": has_linkedin,
                "recent_projects": recent_projects,
            },
            "explanation": explanation,
            "suggestions": suggestions if suggestions else ["Excellent industry alignment!"]
        }
    
    def _calculate_profile_quality(self, student: Student) -> Tuple[float, Dict]:
        """
        Calculate profile quality score (0-15 points)
        
        Factors:
        - Profile completeness (60% of component)
        - Resume uploaded (20% of component)
        - Profile freshness (20% of component)
        """
        profile_completeness = student.profile_completeness or 0
        has_resume = bool(student.resume_url)
        
        # Check if profile updated in last 30 days
        recently_updated = False
        if student.updated_at:
            days_since_update = (datetime.utcnow() - student.updated_at).days
            recently_updated = days_since_update <= 30
        
        # Scoring logic
        completeness_score = profile_completeness * 0.6  # Max 60% from completeness
        resume_score = 20 if has_resume else 0
        freshness_score = 20 if recently_updated else 0
        
        # Normalize to 0-15 range
        component_score = (completeness_score + resume_score + freshness_score) / 100 * self.PROFILE_QUALITY_WEIGHT
        
        suggestions = []
        if profile_completeness < 80:
            suggestions.append("Complete your profile by filling all sections")
        if not has_resume:
            suggestions.append("Upload your resume to improve profile quality")
        if not recently_updated:
            suggestions.append("Keep your profile updated regularly")
        
        explanation = f"Your profile is {profile_completeness}% complete. "
        explanation += f"Resume uploaded: {'Yes' if has_resume else 'No'}. "
        explanation += f"Recently updated: {'Yes' if recently_updated else 'No'}."
        
        return component_score, {
            "metrics": {
                "profile_completeness": profile_completeness,
                "has_resume": has_resume,
                "recently_updated": recently_updated,
            },
            "explanation": explanation,
            "suggestions": suggestions if suggestions else ["Well-maintained profile!"]
        }

