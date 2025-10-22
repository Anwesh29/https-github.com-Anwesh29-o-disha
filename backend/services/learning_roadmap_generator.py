"""
Service for generating personalized learning roadmaps with curated resources.
"""

import logging
import json
import os
from typing import List, Dict
from datetime import datetime, timedelta

from models.student import Student
from models.career_path import CareerPath
from models.learning_resource import LearningResource
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

logger = logging.getLogger(__name__)


class LearningRoadmapGenerator:
    """Service for generating personalized week-by-week learning roadmaps."""

    def __init__(self):
        """Initialize with project templates and skill complexity data."""
        # Load project templates
        templates_path = os.path.join(
            os.path.dirname(__file__), '..', 'data', 'project_templates.json'
        )
        try:
            with open(templates_path) as f:
                self.project_templates = json.load(f)
        except FileNotFoundError:
            logger.warning(f"Project templates file not found at {templates_path}")
            self.project_templates = []
        
        # Load skill complexity mapping
        complexity_path = os.path.join(
            os.path.dirname(__file__), '..', 'data', 'skill_complexity_mapping.json'
        )
        try:
            with open(complexity_path) as f:
                self.skill_complexity = json.load(f)
        except FileNotFoundError:
            logger.warning(f"Skill complexity mapping file not found at {complexity_path}")
            self.skill_complexity = {}

    async def generate_roadmap(
        self,
        student: Student,
        career_path: CareerPath,
        skill_gaps: List[Dict],
        db: AsyncSession,
        weekly_hours: int = 10
    ) -> Dict:
        """
        Generate a personalized learning roadmap.
        
        Args:
            student: Student object
            career_path: Target career path
            skill_gaps: Prioritized list of skill gaps from analyzer
            db: Database session
            weekly_hours: Hours student can dedicate per week (default 10)
            
        Returns:
            Complete roadmap dictionary with weeks, resources, milestones
        """
        try:
            # Calculate total learning hours
            total_hours = sum(gap["estimated_hours"] for gap in skill_gaps)
            
            # Calculate total weeks (add 20% buffer for practice and revision)
            total_hours_with_buffer = int(total_hours * 1.2)
            total_weeks = max(1, (total_hours_with_buffer + weekly_hours - 1) // weekly_hours)
            
            # Find resources for each skill gap
            skill_resources = {}
            for gap in skill_gaps:
                skill_name = gap["skill_name"]
                difficulty = gap["difficulty"]
                resources = await self.find_resources_for_skill(
                    skill_name, difficulty, db, limit=3
                )
                skill_resources[skill_name] = resources
            
            # Organize into weekly structure
            weeks = self._create_weekly_plans(
                skill_gaps, skill_resources, total_weeks, weekly_hours
            )
            
            # Add project milestones
            milestones = self._create_milestones(skill_gaps, total_weeks)
            
            # Calculate estimated completion date
            estimated_completion = datetime.utcnow() + timedelta(weeks=total_weeks)
            
            return {
                "total_weeks": total_weeks,
                "total_hours": total_hours_with_buffer,
                "weeks": weeks,
                "milestones": milestones,
                "estimated_completion_date": estimated_completion.isoformat(),
                "skill_gaps_addressed": [gap["skill_name"] for gap in skill_gaps]
            }
            
        except Exception as e:
            logger.error(f"Error generating roadmap: {str(e)}")
            raise

    async def find_resources_for_skill(
        self,
        skill_name: str,
        difficulty: str,
        db: AsyncSession,
        limit: int = 3
    ) -> List[Dict]:
        """
        Find top learning resources for a specific skill.
        
        Args:
            skill_name: Name of the skill to find resources for
            difficulty: Target difficulty level
            db: Database session
            limit: Maximum number of resources to return
            
        Returns:
            List of resource dictionaries
        """
        try:
            # Query for resources that cover this skill using JSONB containment
            query = select(LearningResource).where(
                LearningResource.is_active == True,
                LearningResource.skills_covered.contains([skill_name])
            ).order_by(
                LearningResource.is_free.desc(),
                LearningResource.rating.desc(),
                LearningResource.estimated_duration_hours.asc()
            )
            
            result = await db.execute(query)
            all_resources = result.scalars().all()
            
            # Filter by difficulty level
            matching_resources = []
            for resource in all_resources:
                # Check difficulty match (exact or one level below)
                if self._is_difficulty_suitable(resource.difficulty_level, difficulty):
                    matching_resources.append({
                        "id": resource.id,
                        "title": resource.title,
                        "platform": resource.platform,
                        "url": resource.url,
                        "resource_type": resource.resource_type,
                        "difficulty_level": resource.difficulty_level,
                        "estimated_duration_hours": resource.estimated_duration_hours,
                        "is_free": resource.is_free,
                        "rating": resource.rating
                    })
                    
                    if len(matching_resources) >= limit:
                        break
            
            return matching_resources[:limit]
            
        except Exception as e:
            logger.error(f"Error finding resources for skill {skill_name}: {str(e)}")
            return []

    def _is_difficulty_suitable(self, resource_difficulty: str, target_difficulty: str) -> bool:
        """Check if resource difficulty is suitable for target difficulty."""
        difficulty_levels = ["beginner", "intermediate", "advanced"]
        
        try:
            resource_idx = difficulty_levels.index(resource_difficulty)
            target_idx = difficulty_levels.index(target_difficulty)
            # Resource can be at target level or one level below
            return resource_idx <= target_idx
        except ValueError:
            return True  # If difficulty not in list, include it

    def _create_weekly_plans(
        self,
        skill_gaps: List[Dict],
        skill_resources: Dict[str, List[Dict]],
        total_weeks: int,
        weekly_hours: int
    ) -> List[Dict]:
        """
        Create week-by-week learning plans that respect total_weeks and weekly_hours budget.
        
        Uses a greedy fill algorithm to allocate skills across exactly total_weeks,
        ensuring each week stays within the weekly_hours budget (with small buffer).
        If skills run out before total_weeks, pads with review/practice weeks.
        """
        weeks = []
        skill_index = 0
        
        # Allow 20% buffer for weekly hours to accommodate learning flexibility
        max_week_hours = weekly_hours * 1.2
        
        # Collect all skills learned for review weeks
        all_learned_skills = []
        
        for week_number in range(1, total_weeks + 1):
            week_skills = []
            week_skill_names = []
            accumulated_hours = 0
            
            # Greedy fill: add skills until we reach the weekly hour budget
            while skill_index < len(skill_gaps):
                skill_gap = skill_gaps[skill_index]
                skill_hours = skill_gap["estimated_hours"]
                
                # Check if adding this skill would exceed weekly budget
                # If first skill of week, add it even if it exceeds (must make progress)
                if len(week_skills) == 0 or (accumulated_hours + skill_hours <= max_week_hours):
                    week_skills.append(skill_gap)
                    week_skill_names.append(skill_gap["skill_name"])
                    accumulated_hours += skill_hours
                    skill_index += 1
                else:
                    # Week is full, move to next week
                    break
            
            # If no skills left, break early (will pad later)
            if not week_skills:
                break
            
            # Track learned skills for review weeks
            all_learned_skills.extend(week_skill_names)
            
            # Collect resources for this week
            week_resources = []
            for skill_gap in week_skills:
                skill_name = skill_gap["skill_name"]
                resources = skill_resources.get(skill_name, [])
                week_resources.extend(resources)
            
            # Remove duplicates while preserving order
            seen = set()
            unique_resources = []
            for res in week_resources:
                if res["id"] not in seen:
                    seen.add(res["id"])
                    unique_resources.append(res)
            
            # Create practice tasks
            practice_tasks = self._generate_practice_tasks(week_skill_names)
            
            # Create checkpoint
            checkpoint = self._generate_checkpoint(week_skill_names)
            
            # Create week title
            if len(week_skill_names) == 1:
                week_title = f"Week {week_number}: {week_skill_names[0]}"
            else:
                week_title = f"Week {week_number}: {', '.join(week_skill_names[:2])}"
                if len(week_skill_names) > 2:
                    week_title += f" and {len(week_skill_names) - 2} more"
            
            weeks.append({
                "week_number": week_number,
                "title": week_title,
                "skills_to_learn": week_skill_names,
                "resources": unique_resources[:5],  # Limit to 5 resources per week
                "practice_tasks": practice_tasks,
                "checkpoint": checkpoint,
                "estimated_hours": int(accumulated_hours)
            })
        
        # Pad with review/practice weeks if we have fewer weeks than total_weeks
        current_week_count = len(weeks)
        if current_week_count < total_weeks:
            # Determine skills to review in each remaining week
            skills_to_review = all_learned_skills.copy()
            
            for week_number in range(current_week_count + 1, total_weeks + 1):
                # Create review week with practice-focused hours
                review_hours = int(weekly_hours * 0.8)  # Less intense than learning weeks
                
                # Rotate through skills for variety
                review_skill_subset = self._select_review_skills(
                    skills_to_review, 
                    week_number - current_week_count - 1
                )
                
                review_tasks = self._generate_review_tasks(review_skill_subset)
                
                weeks.append({
                    "week_number": week_number,
                    "title": f"Week {week_number}: Review and Practice",
                    "skills_to_learn": [],  # No new skills, just review
                    "resources": [],  # Students should use previous resources
                    "practice_tasks": review_tasks,
                    "checkpoint": f"Review and reinforce your understanding of {', '.join(review_skill_subset[:3])}{'...' if len(review_skill_subset) > 3 else ''}. Focus on building confidence through practice.",
                    "estimated_hours": review_hours
                })
        
        return weeks

    def _generate_practice_tasks(self, skills: List[str]) -> List[str]:
        """Generate practice tasks for given skills."""
        tasks = []
        for skill in skills:
            if "React" in skill or "Angular" in skill or "Vue" in skill:
                tasks.append(f"Build a small component using {skill}")
            elif "Python" in skill or "Java" in skill or "JavaScript" in skill:
                tasks.append(f"Solve 5 coding problems in {skill}")
            elif "Docker" in skill or "Kubernetes" in skill:
                tasks.append(f"Create a containerized application with {skill}")
            elif "SQL" in skill or "MongoDB" in skill:
                tasks.append(f"Design and implement a database schema using {skill}")
            elif "Machine Learning" in skill or "Deep Learning" in skill:
                tasks.append(f"Implement a simple model using {skill}")
            else:
                tasks.append(f"Complete hands-on exercises for {skill}")
        
        return tasks

    def _generate_checkpoint(self, skills: List[str]) -> str:
        """Generate checkpoint description for given skills."""
        if len(skills) == 1:
            return f"You should be comfortable with the fundamentals of {skills[0]} and able to work on basic projects."
        else:
            return f"You should understand the basics of {', '.join(skills[:-1])} and {skills[-1]}, and how they work together."

    def _select_review_skills(self, all_skills: List[str], week_offset: int) -> List[str]:
        """
        Select a subset of skills to review in a given review week.
        Rotates through skills to provide variety across review weeks.
        
        Args:
            all_skills: All skills learned so far
            week_offset: Which review week this is (0-indexed)
            
        Returns:
            List of 2-4 skills to focus on this week
        """
        if not all_skills:
            return []
        
        # Determine how many skills to review (2-4)
        num_skills = min(3, len(all_skills))
        
        # Rotate starting point based on week offset
        start_index = (week_offset * num_skills) % len(all_skills)
        
        # Select skills with wraparound
        selected = []
        for i in range(num_skills):
            selected.append(all_skills[(start_index + i) % len(all_skills)])
        
        return selected

    def _generate_review_tasks(self, skills: List[str]) -> List[str]:
        """
        Generate review and practice tasks for given skills.
        
        Args:
            skills: Skills to generate review tasks for
            
        Returns:
            List of practice task descriptions
        """
        if not skills:
            return [
                "Review your notes and course materials",
                "Practice problems from previous weeks",
                "Work on personal projects to apply your skills"
            ]
        
        tasks = [
            f"Review and strengthen your understanding of {', '.join(skills[:2])}",
            "Complete practice exercises from previous weeks",
        ]
        
        # Add skill-specific tasks
        for skill in skills[:2]:  # Focus on first 2 skills
            if any(framework in skill for framework in ["React", "Angular", "Vue", "Django", "Flask"]):
                tasks.append(f"Build a mini-project using {skill} to reinforce concepts")
            elif any(lang in skill for lang in ["Python", "Java", "JavaScript", "C++", "Go"]):
                tasks.append(f"Solve algorithmic problems in {skill}")
            elif any(tech in skill for tech in ["Docker", "Kubernetes", "AWS", "Azure"]):
                tasks.append(f"Set up and configure a {skill} environment")
            elif "SQL" in skill or "Database" in skill:
                tasks.append(f"Practice complex queries and schema design with {skill}")
            else:
                tasks.append(f"Work on hands-on projects involving {skill}")
        
        tasks.append("Reflect on your learning progress and identify areas needing more focus")
        
        return tasks[:5]  # Limit to 5 tasks

    def _create_milestones(self, skill_gaps: List[Dict], total_weeks: int) -> List[Dict]:
        """Create project milestones at key intervals."""
        milestones = []
        
        # Calculate milestone weeks (25%, 50%, 75%, 100%)
        milestone_weeks = [
            max(1, int(total_weeks * 0.25)),
            max(1, int(total_weeks * 0.50)),
            max(1, int(total_weeks * 0.75)),
            total_weeks
        ]
        
        # Get skills learned up to each milestone
        skills_per_milestone = len(skill_gaps) // 4
        
        for idx, week in enumerate(milestone_weeks):
            # Calculate which skills are learned by this milestone
            skills_count = (idx + 1) * skills_per_milestone
            skills_learned = [gap["skill_name"] for gap in skill_gaps[:skills_count]]
            
            # Find matching project template
            milestone = self.create_project_milestone(
                week, skills_learned, self._get_milestone_difficulty(idx)
            )
            milestones.append(milestone)
        
        return milestones

    def _get_milestone_difficulty(self, milestone_index: int) -> str:
        """Get difficulty for milestone based on position."""
        difficulties = ["beginner", "intermediate", "intermediate", "advanced"]
        return difficulties[min(milestone_index, 3)]

    def create_project_milestone(
        self,
        week_number: int,
        skills_learned: List[str],
        difficulty: str
    ) -> Dict:
        """
        Create a project milestone that demonstrates learned skills.
        
        Args:
            week_number: Week when project should be completed
            skills_learned: List of skills learned up to this point
            difficulty: Project difficulty level
            
        Returns:
            Project milestone dictionary
        """
        # Find best matching template
        best_template = None
        max_overlap = 0
        
        skills_set = set(skills_learned)
        
        for template in self.project_templates:
            template_skills = set(template.get("skills_required", []))
            overlap = len(skills_set.intersection(template_skills))
            
            # Check if difficulty matches
            if template.get("difficulty") == difficulty and overlap > max_overlap:
                max_overlap = overlap
                best_template = template
        
        # If template found, use it; otherwise create generic project
        if best_template:
            return {
                "week": week_number,
                "title": best_template["title"],
                "description": best_template["description"],
                "skills_demonstrated": best_template["skills_required"],
                "estimated_time_hours": best_template.get("estimated_hours", 20),
                "difficulty": difficulty
            }
        else:
            # Create generic project
            return {
                "week": week_number,
                "title": f"{difficulty.capitalize()} Project: Apply Your Skills",
                "description": f"Build a project that demonstrates your knowledge of {', '.join(skills_learned[:3])}",
                "skills_demonstrated": skills_learned,
                "estimated_time_hours": 20 if difficulty == "beginner" else 40,
                "difficulty": difficulty
            }


