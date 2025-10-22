"""
Service for analyzing skill gaps between student profile and target career paths.
"""

import logging
import json
import os
from typing import List, Dict, Set, Tuple

from models.student import Student
from models.career_path import CareerPath
from models.student_skill import StudentSkill

logger = logging.getLogger(__name__)


# Predefined skill complexity mapping (base hours for beginner to intermediate)
SKILL_COMPLEXITY = {
    # Programming Languages
    "Python": {"base_hours": 40, "complexity": "medium"},
    "JavaScript": {"base_hours": 35, "complexity": "medium"},
    "Java": {"base_hours": 50, "complexity": "high"},
    "C++": {"base_hours": 60, "complexity": "high"},
    "TypeScript": {"base_hours": 20, "complexity": "low"},
    "Go": {"base_hours": 30, "complexity": "medium"},
    "Rust": {"base_hours": 50, "complexity": "high"},
    "C#": {"base_hours": 45, "complexity": "medium"},
    "PHP": {"base_hours": 30, "complexity": "medium"},
    "Ruby": {"base_hours": 35, "complexity": "medium"},
    
    # Web Development
    "React": {"base_hours": 30, "complexity": "medium"},
    "Node.js": {"base_hours": 25, "complexity": "medium"},
    "Angular": {"base_hours": 35, "complexity": "medium"},
    "Vue.js": {"base_hours": 25, "complexity": "medium"},
    "Django": {"base_hours": 30, "complexity": "medium"},
    "Flask": {"base_hours": 20, "complexity": "low"},
    "Spring Boot": {"base_hours": 40, "complexity": "high"},
    "Express.js": {"base_hours": 15, "complexity": "low"},
    "Next.js": {"base_hours": 20, "complexity": "medium"},
    "HTML/CSS": {"base_hours": 15, "complexity": "low"},
    
    # Databases
    "SQL": {"base_hours": 20, "complexity": "low"},
    "MongoDB": {"base_hours": 15, "complexity": "low"},
    "PostgreSQL": {"base_hours": 25, "complexity": "medium"},
    "MySQL": {"base_hours": 20, "complexity": "low"},
    "Redis": {"base_hours": 10, "complexity": "low"},
    "Elasticsearch": {"base_hours": 25, "complexity": "medium"},
    
    # Cloud & DevOps
    "Docker": {"base_hours": 15, "complexity": "low"},
    "Kubernetes": {"base_hours": 40, "complexity": "high"},
    "AWS": {"base_hours": 50, "complexity": "high"},
    "Azure": {"base_hours": 50, "complexity": "high"},
    "GCP": {"base_hours": 50, "complexity": "high"},
    "CI/CD": {"base_hours": 20, "complexity": "medium"},
    "Terraform": {"base_hours": 25, "complexity": "medium"},
    "Ansible": {"base_hours": 25, "complexity": "medium"},
    
    # Data Science & ML
    "Machine Learning": {"base_hours": 80, "complexity": "high"},
    "Deep Learning": {"base_hours": 100, "complexity": "high"},
    "NLP": {"base_hours": 60, "complexity": "high"},
    "Computer Vision": {"base_hours": 60, "complexity": "high"},
    "TensorFlow": {"base_hours": 40, "complexity": "medium"},
    "PyTorch": {"base_hours": 40, "complexity": "medium"},
    "Pandas": {"base_hours": 20, "complexity": "low"},
    "NumPy": {"base_hours": 15, "complexity": "low"},
    "Scikit-learn": {"base_hours": 25, "complexity": "medium"},
    
    # Mobile Development
    "React Native": {"base_hours": 35, "complexity": "medium"},
    "Flutter": {"base_hours": 40, "complexity": "medium"},
    "Android Development": {"base_hours": 50, "complexity": "high"},
    "iOS Development": {"base_hours": 50, "complexity": "high"},
    
    # Tools & Other
    "Git": {"base_hours": 10, "complexity": "low"},
    "Linux": {"base_hours": 30, "complexity": "medium"},
    "REST API": {"base_hours": 15, "complexity": "low"},
    "GraphQL": {"base_hours": 20, "complexity": "medium"},
    "Microservices": {"base_hours": 35, "complexity": "high"},
}


class SkillGapAnalyzer:
    """Service for analyzing skill gaps between student and target career path."""
    
    def __init__(self):
        """Initialize analyzer and load skill complexity mapping."""
        # Load skill complexity mapping from file
        complexity_path = os.path.join(
            os.path.dirname(__file__), '..', 'data', 'skill_complexity_mapping.json'
        )
        try:
            with open(complexity_path) as f:
                self.skill_complexity_map = json.load(f)
        except FileNotFoundError:
            logger.warning(f"Skill complexity mapping file not found at {complexity_path}")
            self.skill_complexity_map = {}

    def analyze_gaps(self, student: Student, career_path: CareerPath) -> Dict:
        """
        Analyze skill gaps between student profile and target career path.
        
        Args:
            student: Student object with skills relationship loaded
            career_path: CareerPath object with required_skills and preferred_skills
            
        Returns:
            Dictionary with comprehensive gap analysis
        """
        try:
            # Extract student's current skills with proficiency mapping
            student_skills = {}
            if student.skills:
                for skill in student.skills:
                    student_skills[skill.skill_name] = skill.proficiency_level
            
            # Extract career requirements
            required_skills = set(career_path.required_skills or [])
            preferred_skills = set(career_path.preferred_skills or [])
            
            # Calculate matching skills
            student_skill_names = set(student_skills.keys())
            matching_required = student_skill_names.intersection(required_skills)
            matching_preferred = student_skill_names.intersection(preferred_skills)
            
            # Calculate missing skills
            missing_required = required_skills - student_skill_names
            missing_preferred = preferred_skills - student_skill_names
            
            # Calculate match percentage (based on required skills)
            total_required = len(required_skills)
            match_percentage = (len(matching_required) / total_required * 100) if total_required > 0 else 100
            
            # Build detailed skill gaps list
            skill_gaps = []
            
            # Add missing required skills (critical priority)
            for skill in missing_required:
                gap_info = self._create_skill_gap_info(
                    skill_name=skill,
                    priority="critical",
                    current_proficiency=0,
                    target_proficiency=3,  # Assume minimum proficiency of 3 for required skills
                    student_skills=student_skills
                )
                skill_gaps.append(gap_info)
            
            # Add missing preferred skills (important priority)
            for skill in missing_preferred:
                gap_info = self._create_skill_gap_info(
                    skill_name=skill,
                    priority="important",
                    current_proficiency=0,
                    target_proficiency=2,  # Lower target for preferred skills
                    student_skills=student_skills
                )
                skill_gaps.append(gap_info)
            
            # Prioritize gaps
            prioritized_gaps = self.prioritize_gaps(skill_gaps)
            
            # Build strengths list (matching skills)
            strengths = []
            for skill_name in matching_required.union(matching_preferred):
                strengths.append({
                    "skill_name": skill_name,
                    "proficiency_level": student_skills.get(skill_name, 0),
                    "verified": True  # Assume verified if in profile
                })
            
            # Calculate readiness level
            overall_readiness = self.calculate_readiness_level(
                match_percentage, len(missing_required)
            )
            
            # Calculate total estimated hours
            estimated_total_hours = sum(gap["estimated_hours"] for gap in prioritized_gaps)
            
            return {
                "total_required_skills": total_required,
                "matching_skills_count": len(matching_required),
                "missing_required_count": len(missing_required),
                "missing_preferred_count": len(missing_preferred),
                "match_percentage": round(match_percentage, 2),
                "overall_readiness": overall_readiness,
                "skill_gaps": prioritized_gaps,
                "strengths": strengths,
                "estimated_total_hours": estimated_total_hours
            }
            
        except Exception as e:
            logger.error(f"Error analyzing skill gaps: {str(e)}")
            raise

    def _create_skill_gap_info(
        self,
        skill_name: str,
        priority: str,
        current_proficiency: int,
        target_proficiency: int,
        student_skills: Dict[str, int]
    ) -> Dict:
        """Create detailed information for a skill gap."""
        # Get skill complexity from predefined mapping
        skill_info = SKILL_COMPLEXITY.get(skill_name, {"base_hours": 30, "complexity": "medium"})
        base_hours = skill_info["base_hours"]
        complexity = skill_info["complexity"]
        
        # Calculate estimated learning hours based on proficiency gap
        proficiency_gap = target_proficiency - current_proficiency
        estimated_hours = base_hours * (proficiency_gap / 3)  # Normalize to 3-point scale
        
        # Determine difficulty level based on complexity
        difficulty_map = {
            "low": "beginner",
            "medium": "intermediate",
            "high": "advanced"
        }
        difficulty = difficulty_map.get(complexity, "intermediate")
        
        # Check if prerequisites are met using skill complexity mapping
        has_prerequisites, missing_prerequisites = self._check_prerequisites(skill_name, student_skills)
        
        result = {
            "skill_name": skill_name,
            "priority": priority,
            "estimated_hours": int(estimated_hours),
            "difficulty": difficulty,
            "has_prerequisites": has_prerequisites,
            "current_proficiency": current_proficiency,
            "target_proficiency": target_proficiency
        }
        
        # Add missing prerequisites list for transparency if any are missing
        if not has_prerequisites and missing_prerequisites:
            result["missing_prerequisites"] = missing_prerequisites
        
        return result
    
    def _check_prerequisites(self, skill_name: str, student_skills: Dict[str, int]) -> tuple[bool, List[str]]:
        """
        Check if student has prerequisites for a skill.
        
        Args:
            skill_name: Name of the skill to check
            student_skills: Dictionary of student's current skills and proficiency levels
            
        Returns:
            Tuple of (has_all_prerequisites: bool, missing_prerequisites: List[str])
        """
        # Get prerequisite info from skill complexity mapping
        skill_info = self.skill_complexity_map.get(skill_name, {})
        prerequisites = skill_info.get("prerequisites", [])
        
        # If no prerequisites defined, consider them met
        if not prerequisites:
            return True, []
        
        # Check which prerequisites are missing
        missing = []
        for prereq in prerequisites:
            if prereq not in student_skills:
                missing.append(prereq)
        
        # Prerequisites are met if none are missing
        has_all = len(missing) == 0
        return has_all, missing

    def prioritize_gaps(self, skill_gaps: List[Dict]) -> List[Dict]:
        """
        Prioritize skill gaps for optimal learning sequence.
        
        Sort by:
        1. Priority (critical > important > optional)
        2. Prerequisites met (met first)
        3. Estimated learning time (shorter first for quick wins)
        
        Args:
            skill_gaps: List of skill gap dictionaries
            
        Returns:
            Sorted list of skill gaps
        """
        priority_order = {"critical": 0, "important": 1, "optional": 2}
        
        def sort_key(gap):
            return (
                priority_order.get(gap["priority"], 3),
                not gap["has_prerequisites"],  # False (met) comes before True (not met)
                gap["estimated_hours"]
            )
        
        return sorted(skill_gaps, key=sort_key)

    def calculate_readiness_level(self, match_percentage: float, missing_required_count: int) -> str:
        """
        Calculate overall readiness level for the career path.
        
        Args:
            match_percentage: Percentage of required skills matched
            missing_required_count: Number of missing required skills
            
        Returns:
            Readiness level string
        """
        if match_percentage >= 90 and missing_required_count == 0:
            return "ready"
        elif match_percentage >= 70 and missing_required_count <= 2:
            return "nearly_ready"
        elif match_percentage >= 50:
            return "needs_preparation"
        else:
            return "significant_gaps"

