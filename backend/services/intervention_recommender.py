"""
Intervention Recommender Service

Suggests targeted interventions for at-risk students based on profile analysis.
"""

from typing import Dict, List, Optional
import logging

from models.student import Student

logger = logging.getLogger(__name__)


class InterventionRecommender:
    """
    Service for recommending interventions for at-risk students.
    
    Analyzes student profiles to identify weaknesses and maps them to:
    - Skill-building workshops
    - Academic counseling
    - Training programs
    - Mentorship opportunities
    """
    
    # Intervention templates
    INTERVENTIONS = {
        "technical_skills": {
            "intervention_type": "workshop",
            "title": "Technical Skills Bootcamp",
            "description": "Intensive 2-week program covering in-demand technical skills like Docker, Kubernetes, AWS, and system design",
            "estimated_duration": "2 weeks",
            "estimated_impact": "+15% placement probability"
        },
        "web_development": {
            "intervention_type": "workshop",
            "title": "Full Stack Development Workshop",
            "description": "Hands-on workshop covering React, Node.js, databases, and deployment",
            "estimated_duration": "3 weeks",
            "estimated_impact": "+12% placement probability"
        },
        "communication": {
            "intervention_type": "training",
            "title": "Communication & Soft Skills Training",
            "description": "Improve verbal and written communication, presentation skills, and professional etiquette",
            "estimated_duration": "1 week",
            "estimated_impact": "+8% placement probability"
        },
        "resume_building": {
            "intervention_type": "workshop",
            "title": "Resume & LinkedIn Profile Workshop",
            "description": "Create ATS-optimized resume and professional LinkedIn profile",
            "estimated_duration": "2 days",
            "estimated_impact": "+6% placement probability"
        },
        "project_building": {
            "intervention_type": "training",
            "title": "Project Building Bootcamp",
            "description": "Build 2-3 industry-relevant projects with mentorship",
            "estimated_duration": "4 weeks",
            "estimated_impact": "+18% placement probability"
        },
        "interview_prep": {
            "intervention_type": "workshop",
            "title": "Interview Preparation Program",
            "description": "Mock interviews, coding practice, behavioral question training",
            "estimated_duration": "2 weeks",
            "estimated_impact": "+10% placement probability"
        },
        "academic_support": {
            "intervention_type": "counseling",
            "title": "Academic Counseling & Tutoring",
            "description": "One-on-one tutoring and study skills improvement",
            "estimated_duration": "Ongoing",
            "estimated_impact": "+7% placement probability"
        },
        "certification_prep": {
            "intervention_type": "training",
            "title": "Industry Certification Preparation",
            "description": "Prepare for AWS, Azure, or Google Cloud certifications",
            "estimated_duration": "6 weeks",
            "estimated_impact": "+14% placement probability"
        },
        "competitive_coding": {
            "intervention_type": "workshop",
            "title": "Competitive Programming Workshop",
            "description": "Improve problem-solving with LeetCode, HackerRank practice",
            "estimated_duration": "3 weeks",
            "estimated_impact": "+11% placement probability"
        },
        "leadership": {
            "intervention_type": "training",
            "title": "Leadership & Teamwork Workshop",
            "description": "Develop leadership qualities and collaboration skills",
            "estimated_duration": "1 week",
            "estimated_impact": "+5% placement probability"
        }
    }
    
    def recommend_interventions(
        self,
        student: Student,
        placement_probability: float,
        skill_gaps: Optional[List[str]] = None
    ) -> Dict:
        """
        Recommend personalized interventions for at-risk student.
        
        Args:
            student: Student object
            placement_probability: Predicted placement probability (0-1)
            skill_gaps: List of missing critical skills
            
        Returns:
            Dictionary with interventions, estimated impact, and timeline
        """
        try:
            weaknesses = self._identify_weaknesses(student, skill_gaps or [])
            interventions = self._map_weaknesses_to_interventions(weaknesses, placement_probability)
            
            # Prioritize interventions
            prioritized = self._prioritize_interventions(interventions, placement_probability)
            
            # Estimate overall impact
            estimated_impact = self._estimate_total_impact(prioritized)
            
            return {
                "interventions": prioritized,
                "estimated_impact": f"+{estimated_impact}% placement probability",
                "timeline": self._generate_timeline(prioritized),
                "key_weaknesses": weaknesses
            }
            
        except Exception as e:
            logger.error(f"Error recommending interventions for student {student.id}: {str(e)}")
            return {
                "interventions": [],
                "estimated_impact": "+0%",
                "timeline": "No interventions identified",
                "key_weaknesses": []
            }
    
    def generate_workshop_recommendations(
        self,
        skill_gaps: List[str],
        student_count: int
    ) -> List[Dict]:
        """
        Generate workshop recommendations for college based on aggregated skill gaps.
        
        Args:
            skill_gaps: List of skills with significant gaps
            student_count: Number of students affected
            
        Returns:
            List of workshop recommendations
        """
        workshops = []
        
        # Map skill gaps to workshops
        tech_skills = ["Docker", "Kubernetes", "AWS", "Azure", "CI/CD", "DevOps"]
        web_skills = ["React", "Angular", "Vue", "Node.js", "Django", "Flask"]
        coding_skills = ["Data Structures", "Algorithms", "System Design"]
        
        has_tech_gap = any(skill in skill_gaps for skill in tech_skills)
        has_web_gap = any(skill in skill_gaps for skill in web_skills)
        has_coding_gap = any(skill in skill_gaps for skill in coding_skills)
        
        if has_tech_gap:
            workshops.append({
                **self.INTERVENTIONS["technical_skills"],
                "target_students": student_count,
                "priority": "critical" if student_count > 50 else "high"
            })
        
        if has_web_gap:
            workshops.append({
                **self.INTERVENTIONS["web_development"],
                "target_students": student_count,
                "priority": "high"
            })
        
        if has_coding_gap:
            workshops.append({
                **self.INTERVENTIONS["competitive_coding"],
                "target_students": student_count,
                "priority": "critical" if student_count > 50 else "high"
            })
        
        # Always recommend resume and interview prep
        workshops.append({
            **self.INTERVENTIONS["resume_building"],
            "target_students": student_count,
            "priority": "high"
        })
        
        workshops.append({
            **self.INTERVENTIONS["interview_prep"],
            "target_students": student_count,
            "priority": "critical"
        })
        
        return workshops
    
    def estimate_intervention_impact(
        self,
        intervention_type: str,
        current_probability: float
    ) -> float:
        """
        Estimate probability increase from intervention.
        
        Args:
            intervention_type: Type of intervention
            current_probability: Current placement probability
            
        Returns:
            Estimated new probability after intervention
        """
        impact_map = {
            "technical_skills": 0.15,
            "web_development": 0.12,
            "communication": 0.08,
            "resume_building": 0.06,
            "project_building": 0.18,
            "interview_prep": 0.10,
            "academic_support": 0.07,
            "certification_prep": 0.14,
            "competitive_coding": 0.11,
            "leadership": 0.05
        }
        
        impact = impact_map.get(intervention_type, 0.05)
        new_probability = min(current_probability + impact, 1.0)
        
        return new_probability
    
    def _identify_weaknesses(self, student: Student, skill_gaps: List[str]) -> List[str]:
        """Identify key weaknesses in student profile."""
        weaknesses = []
        
        # Check CRS
        if student.career_readiness_score and student.career_readiness_score < 50:
            weaknesses.append("Low Career Readiness Score")
        
        # Check CGPA
        if student.cgpa and student.cgpa < 6.5:
            weaknesses.append("Low CGPA")
        
        # Check skills
        if not student.skills or len(student.skills) < 5:
            weaknesses.append("Limited technical skills")
        
        if skill_gaps:
            weaknesses.append(f"Missing critical skills: {', '.join(skill_gaps[:3])}")
        
        # Check projects
        if not student.projects or len(student.projects) == 0:
            weaknesses.append("No projects")
        
        # Check certifications
        if not student.certifications or len(student.certifications) == 0:
            weaknesses.append("No certifications")
        
        # Check resume
        if not student.resume_url:
            weaknesses.append("No resume uploaded")
        
        return weaknesses
    
    def _map_weaknesses_to_interventions(
        self,
        weaknesses: List[str],
        probability: float
    ) -> List[Dict]:
        """Map identified weaknesses to specific interventions."""
        interventions = []
        
        for weakness in weaknesses:
            if "technical skills" in weakness.lower() or "missing critical skills" in weakness.lower():
                interventions.append({
                    **self.INTERVENTIONS["technical_skills"],
                    "addresses": weakness
                })
                interventions.append({
                    **self.INTERVENTIONS["certification_prep"],
                    "addresses": weakness
                })
            
            if "cgpa" in weakness.lower():
                interventions.append({
                    **self.INTERVENTIONS["academic_support"],
                    "addresses": weakness
                })
            
            if "projects" in weakness.lower():
                interventions.append({
                    **self.INTERVENTIONS["project_building"],
                    "addresses": weakness
                })
            
            if "resume" in weakness.lower():
                interventions.append({
                    **self.INTERVENTIONS["resume_building"],
                    "addresses": weakness
                })
            
            if "certifications" in weakness.lower():
                interventions.append({
                    **self.INTERVENTIONS["certification_prep"],
                    "addresses": weakness
                })
        
        # Always recommend interview prep for at-risk students
        if probability < 0.5:
            interventions.append({
                **self.INTERVENTIONS["interview_prep"],
                "addresses": "Interview readiness"
            })
        
        # Add communication training for very low probability
        if probability < 0.3:
            interventions.append({
                **self.INTERVENTIONS["communication"],
                "addresses": "Overall professional readiness"
            })
        
        # Remove duplicates
        unique_interventions = []
        seen_titles = set()
        for intervention in interventions:
            if intervention["title"] not in seen_titles:
                unique_interventions.append(intervention)
                seen_titles.add(intervention["title"])
        
        return unique_interventions
    
    def _prioritize_interventions(
        self,
        interventions: List[Dict],
        probability: float
    ) -> List[Dict]:
        """Prioritize interventions by urgency and impact."""
        # Assign priority based on probability (urgency)
        if probability < 0.3:
            urgency = "critical"
        elif probability < 0.4:
            urgency = "high"
        else:
            urgency = "medium"
        
        # Add priority to each intervention
        for intervention in interventions:
            intervention["priority"] = urgency
        
        # Sort by estimated impact (extract percentage from string)
        def extract_impact(intervention):
            impact_str = intervention.get("estimated_impact", "+0%")
            return int(impact_str.replace("+", "").replace("%", "").split()[0])
        
        interventions.sort(key=extract_impact, reverse=True)
        
        return interventions
    
    def _estimate_total_impact(self, interventions: List[Dict]) -> int:
        """Estimate total impact of all interventions."""
        total_impact = 0
        for intervention in interventions[:3]:  # Top 3 interventions
            impact_str = intervention.get("estimated_impact", "+0%")
            impact = int(impact_str.replace("+", "").replace("%", "").split()[0])
            # Diminishing returns
            total_impact += impact * 0.7 ** len([i for i in interventions[:3] if i != intervention])
        
        return min(int(total_impact), 50)  # Cap at 50%
    
    def _generate_timeline(self, interventions: List[Dict]) -> str:
        """Generate recommended timeline for interventions."""
        if not interventions:
            return "No timeline available"
        
        # Calculate total duration
        total_weeks = 0
        for intervention in interventions[:3]:  # Top 3
            duration = intervention.get("estimated_duration", "")
            if "week" in duration:
                weeks = int(duration.split()[0])
                total_weeks += weeks
            elif "day" in duration:
                total_weeks += 0.5
        
        if total_weeks == 0:
            return "Start immediately, ongoing support"
        
        return f"Complete top {min(len(interventions), 3)} interventions over {int(total_weeks)} weeks"

