"""
Collaboration Matching Service - Finds peers for team formation and code review.
Reuses collaborative filtering logic from CareerRecommender.
"""

import logging
from typing import List, Dict, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, not_
from models.student import Student
from models.project import Project
from models.student_skill import StudentSkill
from models.project_collaboration import ProjectCollaboration

logger = logging.getLogger(__name__)


class CollaborationMatchingService:
    """
    Service for finding collaboration partners and building project teams.
    """

    async def find_similar_projects(
        self,
        project: Project,
        db: AsyncSession,
        top_k: int = 10
    ) -> List[Dict]:
        """
        Find students working on similar projects (same tech stack, domain, and complexity).
        
        Args:
            project: Project object
            db: Database session
            top_k: Number of similar projects to return
            
        Returns:
            List of similar project dicts with similarity scores and student info
        """
        try:
            # Query all projects except the current one
            query = select(Project).where(
                and_(
                    Project.id != project.id,
                    Project.student_id != project.student_id
                )
            )
            
            result = await db.execute(query)
            all_projects = result.scalars().all()
            
            # Calculate similarity for each project
            similar_projects = []
            for other_project in all_projects:
                # 1. Tech stack similarity (Jaccard similarity) - 60% weight
                tech_similarity = self.calculate_tech_stack_similarity(
                    project.tech_stack or [],
                    other_project.tech_stack or []
                )
                
                # 2. Domain similarity - 10% weight (reduced from 25%)
                # Derive domain from tech stack using common technology groupings
                domain_similarity = self.calculate_domain_similarity(
                    project.tech_stack or [],
                    other_project.tech_stack or []
                )
                
                # 3. Difficulty/complexity similarity - 15% weight
                # Use team_size as a proxy for project complexity
                difficulty_similarity = 0.0
                if project.team_size and other_project.team_size:
                    # Similar team sizes suggest similar complexity
                    size_diff = abs(project.team_size - other_project.team_size)
                    difficulty_similarity = max(1.0 - (size_diff / 5), 0.0)
                elif project.team_size == other_project.team_size:
                    # Both None or both same value
                    difficulty_similarity = 0.5
                
                # Combined similarity score - tech stack is now 75% weight
                similarity = (
                    tech_similarity * 0.75 +
                    domain_similarity * 0.10 +
                    difficulty_similarity * 0.15
                )
                
                if similarity > 0.2:  # Only include reasonably similar projects
                    similar_projects.append({
                        'project_id': str(other_project.id),
                        'project_title': other_project.title,
                        'student_id': str(other_project.student_id),
                        'student_name': f"{other_project.student.first_name} {other_project.student.last_name}" if other_project.student else "Unknown",
                        'tech_stack': other_project.tech_stack,
                        'similarity_score': int(similarity * 100),
                        'github_url': other_project.github_url
                    })
            
            # Sort by similarity descending
            similar_projects.sort(key=lambda x: x['similarity_score'], reverse=True)
            
            return similar_projects[:top_k]
            
        except Exception as e:
            logger.error(f"Error finding similar projects: {str(e)}")
            return []

    async def find_collaboration_partners(
        self,
        student: Student,
        project: Project,
        db: AsyncSession,
        top_k: int = 5
    ) -> List[Dict]:
        """
        Find students with complementary skills for team formation.
        Filters for students who are open to collaboration.
        
        Args:
            student: Current student
            project: Project to find collaborators for
            db: Database session
            top_k: Number of partners to return
            
        Returns:
            List of potential partner dicts with match scores and explanations
        """
        try:
            # Get student's skills
            student_skill_names = [skill.skill_name.lower() for skill in (student.skills or [])]
            project_tech_stack = [tech.lower() for tech in (project.tech_stack or [])]
            
            # Query potential collaborators
            # Same college and similar year (within 1 year difference)
            query = select(Student).where(
                and_(
                    Student.id != student.id,
                    Student.college_id == student.college_id,
                    Student.year >= student.year - 1,
                    Student.year <= student.year + 1,
                    Student.is_active == True
                )
            )
            
            result = await db.execute(query)
            potential_partners = result.scalars().all()
            
            # Screen for partners open to collaboration (have at least one collaboration-enabled project)
            collaboration_ready_partners = []
            for partner in potential_partners:
                has_collaboration_enabled = any(
                    p.collaboration_enabled for p in (partner.projects or [])
                )
                if has_collaboration_enabled:
                    collaboration_ready_partners.append(partner)
            
            # Use filtered list for scoring
            potential_partners = collaboration_ready_partners
            
            # Score each potential partner
            scored_partners = []
            for partner in potential_partners:
                # Get partner's skills
                partner_skill_names = [skill.skill_name.lower() for skill in (partner.skills or [])]
                
                # Calculate complementary skills (they have what student lacks)
                complementary_skills = [
                    tech for tech in project_tech_stack
                    if tech in partner_skill_names and tech not in student_skill_names
                ]
                
                # Calculate common skills (both have)
                common_skills = [
                    tech for tech in project_tech_stack
                    if tech in partner_skill_names and tech in student_skill_names
                ]
                
                # Calculate availability (number of active projects)
                active_projects_count = sum(
                    1 for p in (partner.projects or [])
                    if p.collaboration_enabled or p.collaboration_status != 'solo'
                )
                
                # Get collaboration history
                collaboration_history_query = select(func.count(ProjectCollaboration.id)).where(
                    and_(
                        ProjectCollaboration.student_id == partner.id,
                        ProjectCollaboration.status.in_(['accepted', 'active', 'completed'])
                    )
                )
                collaboration_history_result = await db.execute(collaboration_history_query)
                collaboration_count = collaboration_history_result.scalar() or 0
                
                # Scoring
                # Skill complementarity (40%): More complementary skills = better
                skill_complementarity_score = min(len(complementary_skills) / max(len(project_tech_stack), 1), 1.0)
                
                # Availability (30%): Fewer active projects = more available
                availability_score = max(1.0 - (active_projects_count / 5), 0.2)
                
                # Compatibility (30%): Similar CRS and past collaboration experience
                crs_diff = abs((student.career_readiness_score or 50) - (partner.career_readiness_score or 50))
                compatibility_score = max(1.0 - (crs_diff / 100), 0.5)
                collaboration_bonus = min(collaboration_count / 10, 0.3)
                compatibility_score = min(compatibility_score + collaboration_bonus, 1.0)
                
                # Total match score
                match_score = (
                    skill_complementarity_score * 0.4 +
                    availability_score * 0.3 +
                    compatibility_score * 0.3
                ) * 100
                
                # Generate explanation
                explanation = self._generate_match_explanation(
                    partner,
                    complementary_skills,
                    common_skills,
                    active_projects_count,
                    collaboration_count
                )
                
                if match_score > 20:  # Only include reasonable matches
                    scored_partners.append({
                        'student_id': str(partner.id),
                        'student_name': f"{partner.first_name} {partner.last_name}",
                        'branch': partner.branch,
                        'year': partner.year,
                        'match_score': int(match_score),
                        'complementary_skills': complementary_skills,
                        'common_skills': common_skills,
                        'active_projects': active_projects_count,
                        'collaboration_history': collaboration_count,
                        'explanation': explanation
                    })
            
            # Sort by match score descending
            scored_partners.sort(key=lambda x: x['match_score'], reverse=True)
            
            return scored_partners[:top_k]
            
        except Exception as e:
            logger.error(f"Error finding collaboration partners: {str(e)}")
            return []

    async def find_code_review_partners(
        self,
        student: Student,
        project_tech_stack: List[str],
        db: AsyncSession,
        top_k: int = 5
    ) -> List[Dict]:
        """
        Find students with expertise in project's tech stack for code review.
        
        Args:
            student: Current student
            project_tech_stack: Technologies used in the project
            db: Database session
            top_k: Number of reviewers to return
            
        Returns:
            List of potential reviewer dicts with expertise areas
        """
        try:
            # Query students with high proficiency in project's technologies
            tech_stack_lower = [tech.lower() for tech in project_tech_stack]
            
            # Get all students except current student
            query = select(Student).where(
                and_(
                    Student.id != student.id,
                    Student.is_active == True
                )
            )
            
            result = await db.execute(query)
            all_students = result.scalars().all()
            
            # Score by expertise
            scored_reviewers = []
            for potential_reviewer in all_students:
                # Check expertise in project's tech stack
                expertise_skills = []
                for skill in (potential_reviewer.skills or []):
                    if skill.skill_name.lower() in tech_stack_lower and skill.proficiency_level >= 4:
                        expertise_skills.append(skill.skill_name)
                
                # Count completed projects using same tech stack
                relevant_projects = 0
                for proj in (potential_reviewer.projects or []):
                    if proj.tech_stack:
                        overlap = sum(1 for tech in tech_stack_lower if tech in [t.lower() for t in proj.tech_stack])
                        if overlap > 0:
                            relevant_projects += 1
                
                # Expertise score
                expertise_score = (
                    min(len(expertise_skills) / max(len(tech_stack_lower), 1), 1.0) * 0.7 +
                    min(relevant_projects / 5, 1.0) * 0.3
                ) * 100
                
                if expertise_score > 20:
                    scored_reviewers.append({
                        'student_id': str(potential_reviewer.id),
                        'student_name': f"{potential_reviewer.first_name} {potential_reviewer.last_name}",
                        'branch': potential_reviewer.branch,
                        'year': potential_reviewer.year,
                        'expertise_score': int(expertise_score),
                        'expertise_areas': expertise_skills,
                        'relevant_projects': relevant_projects,
                        'explanation': f"Expert in {', '.join(expertise_skills[:3])}. Completed {relevant_projects} similar projects."
                    })
            
            # Sort by expertise descending
            scored_reviewers.sort(key=lambda x: x['expertise_score'], reverse=True)
            
            return scored_reviewers[:top_k]
            
        except Exception as e:
            logger.error(f"Error finding code review partners: {str(e)}")
            return []

    def calculate_tech_stack_similarity(
        self,
        tech_stack_a: List[str],
        tech_stack_b: List[str]
    ) -> float:
        """
        Calculate Jaccard similarity between two tech stacks.
        
        Args:
            tech_stack_a: First tech stack
            tech_stack_b: Second tech stack
            
        Returns:
            Similarity score (0-1)
        """
        if not tech_stack_a or not tech_stack_b:
            return 0.0
        
        # Convert to lowercase sets
        set_a = set(tech.lower() for tech in tech_stack_a)
        set_b = set(tech.lower() for tech in tech_stack_b)
        
        # Jaccard similarity: intersection / union
        intersection = len(set_a & set_b)
        union = len(set_a | set_b)
        
        if union == 0:
            return 0.0
        
        return intersection / union

    def calculate_domain_similarity(
        self,
        tech_stack_a: List[str],
        tech_stack_b: List[str]
    ) -> float:
        """
        Calculate domain similarity based on tech stack by mapping technologies to domains.
        
        Domain mappings:
        - Web: React, Angular, Vue, HTML, CSS, JavaScript, TypeScript, Node.js, Express, Django, Flask, etc.
        - Mobile: React Native, Flutter, Swift, Kotlin, Android, iOS, etc.
        - Data/ML: Python, TensorFlow, PyTorch, Pandas, NumPy, Scikit-learn, etc.
        - Backend: Node.js, Express, Django, Flask, FastAPI, Spring Boot, etc.
        - DevOps: Docker, Kubernetes, AWS, Azure, GCP, Jenkins, etc.
        
        Args:
            tech_stack_a: First tech stack
            tech_stack_b: Second tech stack
            
        Returns:
            Domain similarity score (0-1)
        """
        if not tech_stack_a or not tech_stack_b:
            return 0.0
        
        # Define domain mappings (tech -> domain)
        domain_map = {
            # Web Development
            'react': 'web', 'angular': 'web', 'vue': 'web', 'html': 'web', 'css': 'web',
            'javascript': 'web', 'typescript': 'web', 'next.js': 'web', 'nuxt': 'web',
            'tailwind': 'web', 'bootstrap': 'web', 'sass': 'web', 'webpack': 'web',
            
            # Mobile Development
            'react native': 'mobile', 'flutter': 'mobile', 'swift': 'mobile',
            'kotlin': 'mobile', 'android': 'mobile', 'ios': 'mobile', 'xamarin': 'mobile',
            
            # Backend
            'node.js': 'backend', 'express': 'backend', 'django': 'backend',
            'flask': 'backend', 'fastapi': 'backend', 'spring boot': 'backend',
            'ruby on rails': 'backend', 'asp.net': 'backend', 'laravel': 'backend',
            
            # Data Science & ML
            'python': 'data_ml', 'tensorflow': 'data_ml', 'pytorch': 'data_ml',
            'pandas': 'data_ml', 'numpy': 'data_ml', 'scikit-learn': 'data_ml',
            'keras': 'data_ml', 'jupyter': 'data_ml', 'r': 'data_ml',
            
            # DevOps & Cloud
            'docker': 'devops', 'kubernetes': 'devops', 'aws': 'devops',
            'azure': 'devops', 'gcp': 'devops', 'jenkins': 'devops',
            'terraform': 'devops', 'ansible': 'devops', 'ci/cd': 'devops',
            
            # Database
            'mongodb': 'database', 'postgresql': 'database', 'mysql': 'database',
            'redis': 'database', 'cassandra': 'database', 'dynamodb': 'database',
        }
        
        # Map tech stacks to domains
        domains_a = set()
        for tech in tech_stack_a:
            tech_lower = tech.lower()
            if tech_lower in domain_map:
                domains_a.add(domain_map[tech_lower])
        
        domains_b = set()
        for tech in tech_stack_b:
            tech_lower = tech.lower()
            if tech_lower in domain_map:
                domains_b.add(domain_map[tech_lower])
        
        # If no domains could be derived, return 0
        if not domains_a or not domains_b:
            return 0.0
        
        # Calculate Jaccard similarity between domain sets
        intersection = len(domains_a & domains_b)
        union = len(domains_a | domains_b)
        
        if union == 0:
            return 0.0
        
        return intersection / union

    async def build_collaboration_network(
        self,
        student: Student,
        db: AsyncSession
    ) -> Dict:
        """
        Build collaboration network for student (for analytics).
        
        Args:
            student: Student object
            db: Database session
            
        Returns:
            Dict with collaborators, collaboration_count, network_size
        """
        try:
            # Query all accepted collaborations
            query = select(ProjectCollaboration).where(
                and_(
                    ProjectCollaboration.student_id == student.id,
                    ProjectCollaboration.status.in_(['accepted', 'active', 'completed'])
                )
            )
            
            result = await db.execute(query)
            collaborations = result.scalars().all()
            
            # Build collaborator list
            collaborators = []
            for collab in collaborations:
                if collab.project and collab.project.student:
                    collaborators.append({
                        'student_id': str(collab.project.student_id),
                        'student_name': f"{collab.project.student.first_name} {collab.project.student.last_name}",
                        'project_title': collab.project.title,
                        'collaboration_type': collab.collaboration_type
                    })
            
            return {
                'collaborators': collaborators,
                'collaboration_count': len(collaborations),
                'network_size': len(set(c['student_id'] for c in collaborators))
            }
            
        except Exception as e:
            logger.error(f"Error building collaboration network: {str(e)}")
            return {'collaborators': [], 'collaboration_count': 0, 'network_size': 0}

    def _generate_match_explanation(
        self,
        partner: Student,
        complementary_skills: List[str],
        common_skills: List[str],
        active_projects: int,
        collaboration_history: int
    ) -> str:
        """Generate explanation for why partner is a good match."""
        parts = []
        
        if complementary_skills:
            skills_str = ", ".join(complementary_skills[:3])
            if len(complementary_skills) > 3:
                skills_str += f", and {len(complementary_skills) - 3} more"
            parts.append(f"Strong in {skills_str} (skills that complement yours)")
        
        if common_skills:
            parts.append(f"Shared expertise in {', '.join(common_skills[:2])}")
        
        if collaboration_history > 0:
            parts.append(f"Active collaborator with {collaboration_history} past team projects")
        
        if active_projects < 3:
            parts.append("Available for collaboration")
        
        if not parts:
            parts.append(f"Fellow {partner.branch} student from your college")
        
        return ". ".join(parts) + "."

