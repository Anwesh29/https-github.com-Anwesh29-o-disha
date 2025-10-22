"""
Project Suggestion Service - Analyzes skill gaps and suggests relevant project ideas.
Follows the pattern from SkillGapAnalyzer and LearningRoadmapGenerator.
"""

import logging
from typing import List, Dict, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func
from models.student import Student
from models.project_template import ProjectTemplate
from models.student_skill import StudentSkill
from models.project import Project

logger = logging.getLogger(__name__)


class ProjectSuggestionService:
    """
    Service for analyzing skill gaps and suggesting personalized project ideas.
    """

    async def suggest_projects(
        self,
        student: Student,
        target_role: str,
        skill_gaps: List[Dict],
        db: AsyncSession,
        count: int = 5,
        domain: Optional[str] = None,
        difficulty: Optional[str] = None
    ) -> List[Dict]:
        """
        Generate personalized project suggestions based on skill gaps.
        
        Args:
            student: Student object
            target_role: Target career path for context
            skill_gaps: List of skill gap dictionaries from SkillGapAnalyzer
            db: Database session
            count: Number of suggestions to return
            domain: Optional domain filter
            difficulty: Optional difficulty filter
            
        Returns:
            List of project suggestion dicts with scores and explanations
        """
        try:
            # Extract skill names from gap objects
            gap_skill_names = [gap.get('skill_name') if isinstance(gap, dict) else gap for gap in skill_gaps]
            
            # Query templates that address these skill gaps
            templates = await self.map_gaps_to_templates(gap_skill_names, domain, db)
            
            if not templates:
                # Fall back to general templates for the role/domain
                templates = await self._get_general_templates(db, domain, difficulty)
            
            # Filter by difficulty if provided
            if difficulty and difficulty != 'all':
                templates = [t for t in templates if t.difficulty == difficulty]
            
            # Get student's existing project count for difficulty matching
            existing_projects_count = len(student.projects) if student.projects else 0
            
            # Score and rank templates
            scored_suggestions = []
            for template in templates:
                # Calculate individual scores
                gap_coverage_score = self._calculate_gap_coverage(template, gap_skill_names)
                difficulty_match_score = self.calculate_difficulty_match(student, template.difficulty, existing_projects_count)
                role_relevance_score = self._calculate_role_relevance(template, target_role)
                popularity_score = self._calculate_popularity_score(template)
                
                # Weighted total score (0-100)
                total_score = (
                    gap_coverage_score * 0.4 +
                    difficulty_match_score * 0.3 +
                    role_relevance_score * 0.2 +
                    popularity_score * 0.1
                ) * 100
                
                # Generate personalized explanation
                explanation = self.generate_project_explanation(template, student, gap_skill_names)
                
                # Estimate completion time
                personalized_hours = self.estimate_completion_time(template, student)
                
                # Identify which gaps this project addresses
                gaps_addressed = [
                    skill for skill in gap_skill_names
                    if skill in template.skills_learned
                ]
                
                suggestion = {
                    'template_id': str(template.id),
                    'title': template.title,
                    'description': template.description,
                    'domain': template.domain,
                    'difficulty': template.difficulty,
                    'skills_required': template.skills_required,
                    'skills_learned': template.skills_learned,
                    'estimated_hours': template.estimated_hours,
                    'personalized_hours': personalized_hours,
                    'learning_outcomes': template.learning_outcomes,
                    'example_features': template.example_features,
                    'tech_stack': template.tech_stack,
                    'resource_links': template.resource_links or [],
                    'github_examples': template.github_examples or [],
                    'why_recommended': explanation,
                    'skill_gaps_addressed': gaps_addressed,
                    'match_score': int(total_score)
                }
                
                scored_suggestions.append(suggestion)
            
            # Sort by score descending
            scored_suggestions.sort(key=lambda x: x['match_score'], reverse=True)
            
            # Select top suggestions with difficulty progression
            final_suggestions = self._ensure_difficulty_progression(scored_suggestions, count)
            
            return final_suggestions[:count]
            
        except Exception as e:
            logger.error(f"Error generating project suggestions: {str(e)}")
            raise

    async def map_gaps_to_templates(
        self,
        skill_gaps: List[str],
        domain: Optional[str],
        db: AsyncSession
    ) -> List[ProjectTemplate]:
        """
        Map skill gaps to project templates that address those gaps.
        
        Args:
            skill_gaps: List of skill names
            domain: Optional domain filter
            db: Database session
            
        Returns:
            List of matching ProjectTemplate objects
        """
        try:
            # Build query
            query = select(ProjectTemplate).where(ProjectTemplate.is_active == True)
            
            # Filter by domain if provided
            if domain and domain != 'all':
                query = query.where(ProjectTemplate.domain == domain)
            
            # Order by usage count (popular templates first)
            query = query.order_by(ProjectTemplate.usage_count.desc())
            
            # Execute query
            result = await db.execute(query)
            templates = result.scalars().all()
            
            # Filter templates that address at least one skill gap
            relevant_templates = []
            for template in templates:
                skills_learned = template.skills_learned or []
                if any(gap.lower() in [s.lower() for s in skills_learned] for gap in skill_gaps):
                    relevant_templates.append(template)
            
            # Sort by number of gaps addressed (descending)
            relevant_templates.sort(
                key=lambda t: sum(1 for gap in skill_gaps if gap.lower() in [s.lower() for s in (t.skills_learned or [])]),
                reverse=True
            )
            
            return relevant_templates
            
        except Exception as e:
            logger.error(f"Error mapping gaps to templates: {str(e)}")
            return []

    def calculate_difficulty_match(
        self,
        student: Student,
        template_difficulty: str,
        existing_projects_count: int
    ) -> float:
        """
        Determine appropriate difficulty based on student's level.
        
        Args:
            student: Student object
            template_difficulty: Template difficulty (beginner, intermediate, advanced)
            existing_projects_count: Number of existing projects
            
        Returns:
            Match score (0-1) indicating if difficulty is appropriate
        """
        # Determine student level
        crs = student.career_readiness_score or 0
        
        # Student level: beginner (CRS < 40, < 2 projects), intermediate (CRS 40-70, 2-5 projects), advanced (CRS > 70, > 5 projects)
        if crs < 40 and existing_projects_count < 2:
            student_level = 'beginner'
        elif crs > 70 and existing_projects_count > 5:
            student_level = 'advanced'
        else:
            student_level = 'intermediate'
        
        # Match matrix
        match_matrix = {
            'beginner': {'beginner': 1.0, 'intermediate': 0.5, 'advanced': 0.2},
            'intermediate': {'beginner': 0.7, 'intermediate': 1.0, 'advanced': 0.6},
            'advanced': {'beginner': 0.4, 'intermediate': 0.8, 'advanced': 1.0}
        }
        
        return match_matrix.get(student_level, {}).get(template_difficulty, 0.5)

    def generate_project_explanation(
        self,
        template: ProjectTemplate,
        student: Student,
        skill_gaps: List[str]
    ) -> str:
        """
        Generate human-readable explanation for why this project is recommended.
        
        Args:
            template: ProjectTemplate object
            student: Student object
            skill_gaps: List of skill gaps
            
        Returns:
            Explanation string
        """
        # Identify gaps this project addresses
        addressed_gaps = [
            skill for skill in skill_gaps
            if skill.lower() in [s.lower() for s in (template.skills_learned or [])]
        ]
        
        if addressed_gaps:
            gaps_str = ", ".join(addressed_gaps[:3])
            if len(addressed_gaps) > 3:
                gaps_str += f", and {len(addressed_gaps) - 3} more"
            
            explanation = f"This project will help you learn {gaps_str}"
            
            # Add context about role relevance
            if template.domain:
                explanation += f". It's a great {template.domain.replace('_', ' ')} project"
            
            # Add learning outcome highlight
            if template.learning_outcomes and len(template.learning_outcomes) > 0:
                explanation += f", where you'll {template.learning_outcomes[0].lower()}"
            
            return explanation
        else:
            # Generic explanation
            return f"Build your skills in {template.domain.replace('_', ' ')} with this hands-on project."

    def estimate_completion_time(
        self,
        template: ProjectTemplate,
        student: Student
    ) -> int:
        """
        Adjust template estimated hours based on student's skill level.
        
        Args:
            template: ProjectTemplate object
            student: Student object
            
        Returns:
            Personalized time estimate in hours
        """
        base_hours = template.estimated_hours
        
        # Get student's skills
        student_skill_names = [skill.skill_name.lower() for skill in (student.skills or [])]
        required_skills = [s.lower() for s in (template.skills_required or [])]
        
        # Calculate skill overlap
        if required_skills:
            overlap = sum(1 for skill in required_skills if skill in student_skill_names)
            overlap_ratio = overlap / len(required_skills)
            
            # If student has some required skills, reduce time by 20-30%
            if overlap_ratio > 0.5:
                return int(base_hours * 0.75)
            elif overlap_ratio > 0.2:
                return int(base_hours * 0.85)
        
        # If student is beginner (low CRS, few projects), increase time by 30-50%
        crs = student.career_readiness_score or 0
        existing_projects = len(student.projects) if student.projects else 0
        
        if crs < 40 and existing_projects < 2:
            return int(base_hours * 1.4)
        
        return base_hours

    def _calculate_gap_coverage(self, template: ProjectTemplate, skill_gaps: List[str]) -> float:
        """Calculate how many skill gaps this template addresses (0-1)."""
        if not skill_gaps:
            return 0.5
        
        skills_learned = [s.lower() for s in (template.skills_learned or [])]
        gaps_addressed = sum(1 for gap in skill_gaps if gap.lower() in skills_learned)
        
        return min(gaps_addressed / len(skill_gaps), 1.0)

    def _calculate_role_relevance(self, template: ProjectTemplate, target_role: str) -> float:
        """Calculate relevance to target career path (0-1)."""
        # Simple keyword matching for now
        role_keywords = target_role.lower().split()
        template_text = f"{template.domain} {template.title} {template.description}".lower()
        
        matches = sum(1 for keyword in role_keywords if keyword in template_text)
        return min(matches / max(len(role_keywords), 1), 1.0)

    def _calculate_popularity_score(self, template: ProjectTemplate) -> float:
        """Calculate popularity score based on usage and completion rate (0-1)."""
        usage_score = min(template.usage_count / 100, 1.0)  # Normalize to 100 uses
        completion_score = template.avg_completion_rate or 0.5
        return (usage_score + completion_score) / 2

    def _ensure_difficulty_progression(self, suggestions: List[Dict], count: int) -> List[Dict]:
        """Ensure difficulty progression in suggestions (easier first)."""
        difficulty_order = {'beginner': 1, 'intermediate': 2, 'advanced': 3}
        
        # Group by difficulty
        by_difficulty = {'beginner': [], 'intermediate': [], 'advanced': []}
        for suggestion in suggestions:
            diff = suggestion['difficulty']
            if diff in by_difficulty:
                by_difficulty[diff].append(suggestion)
        
        # Select with progression: start with easier, progress to harder
        result = []
        
        # Try to include at least one from each difficulty
        if by_difficulty['beginner']:
            result.append(by_difficulty['beginner'][0])
        if by_difficulty['intermediate'] and len(result) < count:
            result.extend(by_difficulty['intermediate'][:2])
        if by_difficulty['advanced'] and len(result) < count:
            result.extend(by_difficulty['advanced'][:1])
        
        # Fill remaining slots with highest-scored suggestions
        remaining_count = count - len(result)
        if remaining_count > 0:
            remaining_suggestions = [s for s in suggestions if s not in result]
            result.extend(remaining_suggestions[:remaining_count])
        
        return result

    async def _get_general_templates(
        self,
        db: AsyncSession,
        domain: Optional[str] = None,
        difficulty: Optional[str] = None
    ) -> List[ProjectTemplate]:
        """Get general popular templates as fallback."""
        query = select(ProjectTemplate).where(
            ProjectTemplate.is_active == True
        )
        
        # Apply domain filter
        if domain and domain != 'all':
            query = query.where(ProjectTemplate.domain == domain)
        
        # Apply difficulty filter
        if difficulty and difficulty != 'all':
            query = query.where(ProjectTemplate.difficulty == difficulty)
        
        query = query.order_by(
            ProjectTemplate.usage_count.desc()
        ).limit(20)
        
        result = await db.execute(query)
        return result.scalars().all()

