"""
Job-Student Matching Service

Implements a hybrid matching algorithm with 5 weighted components:
1. Skill Matching (40%): TF-IDF + cosine similarity for semantic skill matching
2. Experience (20%): Project count and experience vs job requirements
3. Cultural Fit (15%): Location, team collaboration, remote work alignment
4. Growth Potential (15%): CRS, learning velocity, skill diversity
5. Practical Factors (10%): Year alignment, CGPA, availability
"""

import logging
from typing import List, Dict, Tuple, Optional
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from datetime import datetime, timedelta

from models.student import Student
from models.job import Job
from models.job_skill import JobSkill
from models.student_skill import StudentSkill
from models.certification import Certification
from models.project import Project

logger = logging.getLogger(__name__)


class MatchingService:
    """Service for calculating job-student match scores using hybrid algorithm"""
    
    # Component weights (must sum to 1.0)
    SKILL_MATCHING_WEIGHT = 0.40  # 40%
    EXPERIENCE_WEIGHT = 0.20  # 20%
    CULTURAL_FIT_WEIGHT = 0.15  # 15%
    GROWTH_POTENTIAL_WEIGHT = 0.15  # 15%
    PRACTICAL_FACTORS_WEIGHT = 0.10  # 10%
    
    def __init__(self, vector_search_service: Optional['VectorSearchService'] = None):
        """
        Initialize TF-IDF vectorizer and optional vector search service
        
        Args:
            vector_search_service: Optional VectorSearchService for semantic similarity
        """
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=500,
            ngram_range=(1, 2),
            stop_words='english',
            lowercase=True
        )
        self.vector_search_service = vector_search_service
        logger.info("MatchingService initialized with TF-IDF vectorizer")
    
    def calculate_match_score(self, student: Student, job: Job) -> Tuple[int, Dict]:
        """
        Calculate overall match score between student and job
        
        Args:
            student: Student object with skills, projects, certifications
            job: Job object with required and preferred skills
            
        Returns:
            Tuple of (overall_score: int 0-100, explanation: dict with component breakdowns)
        """
        try:
            # Calculate all 5 components
            skill_score, skill_details = self._calculate_skill_matching(student, job)
            exp_score, exp_details = self._calculate_experience_match(student, job)
            cultural_score, cultural_details = self._calculate_cultural_fit(student, job)
            growth_score, growth_details = self._calculate_growth_potential(student, job)
            practical_score, practical_details = self._calculate_practical_factors(student, job)
            
            # Calculate overall score by summing normalized component scores
            # Normalize each component to 0-100 then apply weights
            skill_normalized = (skill_score / 40) * 100
            exp_normalized = (exp_score / 20) * 100
            cultural_normalized = (cultural_score / 15) * 100
            growth_normalized = (growth_score / 15) * 100
            practical_normalized = (practical_score / 10) * 100
            
            overall_score = (
                skill_normalized * self.SKILL_MATCHING_WEIGHT +
                exp_normalized * self.EXPERIENCE_WEIGHT +
                cultural_normalized * self.CULTURAL_FIT_WEIGHT +
                growth_normalized * self.GROWTH_POTENTIAL_WEIGHT +
                practical_normalized * self.PRACTICAL_FACTORS_WEIGHT
            )
            
            # Round to integer
            overall_score = int(round(overall_score))
            
            # Build explanation
            explanation = {
                "skill_matching": {
                    "score": skill_score,
                    "max_score": 40,
                    "percentage": (skill_score / 40) * 100,
                    "details": skill_details
                },
                "experience": {
                    "score": exp_score,
                    "max_score": 20,
                    "percentage": (exp_score / 20) * 100,
                    "details": exp_details
                },
                "cultural_fit": {
                    "score": cultural_score,
                    "max_score": 15,
                    "percentage": (cultural_score / 15) * 100,
                    "details": cultural_details
                },
                "growth_potential": {
                    "score": growth_score,
                    "max_score": 15,
                    "percentage": (growth_score / 15) * 100,
                    "details": growth_details
                },
                "practical_factors": {
                    "score": practical_score,
                    "max_score": 10,
                    "percentage": (practical_score / 10) * 100,
                    "details": practical_details
                }
            }
            
            logger.debug(f"Calculated match score {overall_score} for student {student.id} and job {job.id}")
            return overall_score, explanation
            
        except Exception as e:
            logger.error(f"Error calculating match score: {str(e)}", exc_info=True)
            raise
    
    def _calculate_skill_matching(self, student: Student, job: Job) -> Tuple[float, Dict]:
        """
        Calculate skill matching score using TF-IDF and cosine similarity
        
        Returns:
            Tuple of (score: 0-40, details: dict)
        """
        try:
            # Extract student skills with proficiency weighting
            student_skills_text = self._build_student_skills_text(student)
            
            # Extract job skills (required and preferred)
            job_skills_text = self._build_job_skills_text(job)
            
            # If either has no skills, return low score
            if not student_skills_text or not job_skills_text:
                return 0.0, {
                    "cosine_similarity": 0.0,
                    "required_match_count": 0,
                    "preferred_match_count": 0,
                    "matching_skills": [],
                    "missing_skills": []
                }
            
            # Calculate TF-IDF cosine similarity
            corpus = [student_skills_text, job_skills_text]
            tfidf_matrix = self.tfidf_vectorizer.fit_transform(corpus)
            cosine_sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            
            # Get skill lists for exact matching
            student_skill_names = {skill.skill_name.lower() for skill in student.skills} if student.skills else set()
            job_required_skills = {skill.skill_name.lower() for skill in job.skills if (skill.importance or '').lower() == 'required'} if job.skills else set()
            job_preferred_skills = {skill.skill_name.lower() for skill in job.skills if (skill.importance or '').lower() != 'required'} if job.skills else set()
            
            # Count exact matches
            required_match_count = len(student_skill_names & job_required_skills)
            preferred_match_count = len(student_skill_names & job_preferred_skills)
            
            # Calculate required skills match percentage
            required_match_pct = required_match_count / len(job_required_skills) if job_required_skills else 1.0
            
            # Calculate preferred skills match percentage
            preferred_match_pct = preferred_match_count / len(job_preferred_skills) if job_preferred_skills else 1.0
            
            # Weighted score: 70% required skills, 30% preferred skills
            base_score = (required_match_pct * 0.7 + preferred_match_pct * 0.3) * 40
            
            # Calculate semantic similarity if available
            semantic_sim = 0.0
            if self.vector_search_service:
                try:
                    semantic_sim = self.vector_search_service.calculate_semantic_similarity(student, job)
                    logger.debug(f"Semantic similarity calculated: {semantic_sim}")
                except Exception as e:
                    logger.warning(f"Failed to calculate semantic similarity, falling back to TF-IDF only: {e}")
            
            # Blend three similarity scores: exact match (40%) + TF-IDF (40%) + semantic (20%)
            if semantic_sim > 0:
                final_score = (base_score * 0.4) + (cosine_sim * 40 * 0.4) + (semantic_sim * 40 * 0.2)
                logger.debug("Using enhanced matching with semantic similarity")
            else:
                # Fallback to original blending if semantic similarity unavailable
                final_score = (base_score * 0.6) + (cosine_sim * 40 * 0.4)
                logger.debug("Using traditional matching (semantic similarity unavailable)")
            
            # Cap at 40
            final_score = min(final_score, 40.0)
            
            # Identify matching and missing skills
            matching_skills = list(student_skill_names & (job_required_skills | job_preferred_skills))
            missing_skills = list((job_required_skills | job_preferred_skills) - student_skill_names)
            
            details = {
                "cosine_similarity": float(cosine_sim),
                "semantic_similarity": float(semantic_sim) if semantic_sim > 0 else None,
                "required_match_count": required_match_count,
                "total_required": len(job_required_skills),
                "preferred_match_count": preferred_match_count,
                "total_preferred": len(job_preferred_skills),
                "matching_skills": matching_skills[:10],  # Top 10
                "missing_skills": missing_skills[:10]  # Top 10
            }
            
            return final_score, details
            
        except Exception as e:
            logger.error(f"Error in skill matching calculation: {str(e)}", exc_info=True)
            return 0.0, {}
    
    def _build_student_skills_text(self, student: Student) -> str:
        """Build weighted skill text for student based on proficiency levels"""
        if not student.skills:
            return ""
        
        skill_texts = []
        for skill in student.skills:
            # Repeat skill name based on proficiency (1-5)
            proficiency = skill.proficiency_level or 3
            skill_texts.extend([skill.skill_name] * proficiency)
        
        return " ".join(skill_texts)
    
    def _build_job_skills_text(self, job: Job) -> str:
        """Build weighted skill text for job (required skills weighted higher)"""
        if not job.skills:
            return ""
        
        skill_texts = []
        for skill in job.skills:
            # Required skills get 3x weight, preferred skills get 1x weight
            is_required = (skill.importance or '').lower() == 'required'
            weight = 3 if is_required else 1
            skill_texts.extend([skill.skill_name] * weight)
        
        return " ".join(skill_texts)
    
    def _calculate_experience_match(self, student: Student, job: Job) -> Tuple[float, Dict]:
        """
        Calculate experience matching score
        
        Returns:
            Tuple of (score: 0-20, details: dict)
        """
        try:
            # Calculate student's equivalent experience
            project_count = len(student.projects) if student.projects else 0
            project_experience_months = project_count * 2  # Each project = 2 months
            
            # Count certifications as learning indicators (bonus)
            cert_count = len(student.certifications) if student.certifications else 0
            cert_bonus_months = cert_count * 1  # Each cert = 1 month equivalent
            
            student_experience_months = project_experience_months + cert_bonus_months
            
            # Get job's required experience
            required_experience_months = job.experience_required or 0
            
            # If no experience required, full score
            if required_experience_months == 0:
                return 20.0, {
                    "student_experience_months": student_experience_months,
                    "required_experience_months": 0,
                    "experience_ratio": 1.0,
                    "meets_requirement": True
                }
            
            # Calculate experience ratio
            experience_ratio = student_experience_months / required_experience_months
            
            # Scoring logic
            if experience_ratio >= 1.0:
                score = 20.0  # 100%
            elif experience_ratio >= 0.7:
                score = 16.0  # 80%
            elif experience_ratio >= 0.5:
                score = 12.0  # 60%
            else:
                score = experience_ratio * 20.0  # Proportional
            
            details = {
                "student_experience_months": student_experience_months,
                "required_experience_months": required_experience_months,
                "experience_ratio": float(experience_ratio),
                "meets_requirement": experience_ratio >= 1.0,
                "project_count": project_count,
                "certification_count": cert_count
            }
            
            return score, details
            
        except Exception as e:
            logger.error(f"Error in experience matching calculation: {str(e)}", exc_info=True)
            return 0.0, {}
    
    def _calculate_cultural_fit(self, student: Student, job: Job) -> Tuple[float, Dict]:
        """
        Calculate cultural fit score based on location, team experience, remote readiness
        
        Returns:
            Tuple of (score: 0-15, details: dict)
        """
        try:
            score = 0.0
            
            # Location match (40% of component)
            location_match = False
            if student.college and job.location:
                student_city = student.college.city.lower() if student.college.city else ""
                student_state = student.college.state.lower() if student.college.state else ""
                job_location = job.location.lower()
                
                if student_city and student_city in job_location:
                    score += 6.0  # 40% of 15 = 6
                    location_match = True
                elif student_state and student_state in job_location:
                    # Same state (partial match)
                    score += 3.0  # 20% of 15 = 3
                    location_match = True
            
            # Team collaboration experience (30% of component)
            team_experience = False
            if student.projects:
                # Heuristic: if student has multiple projects, likely has team experience
                if len(student.projects) >= 2:
                    score += 4.5  # 30% of 15 = 4.5
                    team_experience = True
            
            # Remote readiness (30% of component)
            remote_ready = False
            if job.job_type and 'remote' in job.job_type.lower():
                # Check if student has remote-friendly skills (communication tools, collaboration)
                remote_skills = {'git', 'github', 'gitlab', 'slack', 'zoom', 'teams', 'jira', 'trello'}
                if student.skills:
                    student_skill_names = {skill.skill_name.lower() for skill in student.skills}
                    if remote_skills & student_skill_names:
                        score += 4.5  # 30% of 15 = 4.5
                        remote_ready = True
            else:
                # If not remote, give partial credit (neutral)
                score += 2.25  # 15% of 15
                remote_ready = True
            
            details = {
                "location_match": location_match,
                "team_experience": team_experience,
                "remote_ready": remote_ready,
                "student_location": student.college.city if student.college else None,
                "job_location": job.location
            }
            
            return score, details
            
        except Exception as e:
            logger.error(f"Error in cultural fit calculation: {str(e)}", exc_info=True)
            return 0.0, {}
    
    def _calculate_growth_potential(self, student: Student, job: Job) -> Tuple[float, Dict]:
        """
        Calculate growth potential score based on CRS, learning velocity, skill diversity
        
        Returns:
            Tuple of (score: 0-15, details: dict)
        """
        try:
            score = 0.0
            
            # CRS contribution (50% of component)
            crs = student.career_readiness_score or 0
            crs_contribution = (crs / 100) * 7.5  # 50% of 15 = 7.5
            score += crs_contribution
            
            # Recent learning activity (25% of component)
            recent_learning = False
            if student.certifications:
                # Check for certifications in last 6 months
                six_months_ago = datetime.utcnow() - timedelta(days=180)
                recent_certs = [
                    cert for cert in student.certifications
                    if getattr(cert, 'issue_date', getattr(cert, 'date_obtained', None)) and 
                       getattr(cert, 'issue_date', getattr(cert, 'date_obtained', None)) >= six_months_ago
                ]
                if recent_certs:
                    score += 3.75  # 25% of 15 = 3.75
                    recent_learning = True
            
            # Skill diversity (25% of component)
            skill_diversity = 0
            if student.skills:
                # Count unique skill categories (heuristic: first word of skill name)
                skill_categories = set()
                for skill in student.skills:
                    # Extract category from skill name (e.g., "Python Programming" -> "Python")
                    category = skill.skill_name.split()[0].lower()
                    skill_categories.add(category)
                
                skill_diversity = len(skill_categories)
                
                # Award points if diverse (3+ categories)
                if skill_diversity >= 3:
                    score += 3.75  # 25% of 15 = 3.75
                elif skill_diversity >= 2:
                    score += 2.0  # Partial credit
            
            # CRS trajectory (bonus from history if improving)
            trajectory = "stable"
            if hasattr(student, 'crs_history') and student.crs_history and len(student.crs_history) >= 2:
                sorted_history = sorted(student.crs_history, key=lambda x: x.calculated_at)
                if len(sorted_history) >= 2:
                    recent_crs = sorted_history[-1].score
                    older_crs = sorted_history[-2].score
                    if recent_crs > older_crs + 5:
                        trajectory = "improving"
                        score += 0.5  # Bonus for improvement
                    elif recent_crs < older_crs - 5:
                        trajectory = "declining"
            
            details = {
                "crs": crs,
                "recent_learning": recent_learning,
                "skill_diversity": skill_diversity,
                "trajectory": trajectory
            }
            
            return score, details
            
        except Exception as e:
            logger.error(f"Error in growth potential calculation: {str(e)}", exc_info=True)
            return 0.0, {}
    
    def _calculate_practical_factors(self, student: Student, job: Job) -> Tuple[float, Dict]:
        """
        Calculate practical factors score (year alignment, CGPA, availability)
        
        Returns:
            Tuple of (score: 0-10, details: dict)
        """
        try:
            score = 0.0
            
            # Year alignment (40% of component)
            year_match = False
            student_year = student.year or 0
            
            # Full-time jobs: 4th year students
            # Internships: 3rd year students
            is_internship = job.job_type and 'intern' in job.job_type.lower()
            
            if is_internship and student_year == 3:
                score += 4.0  # 40% of 10 = 4
                year_match = True
            elif not is_internship and student_year == 4:
                score += 4.0
                year_match = True
            elif student_year >= 3:
                score += 2.0  # Partial credit for 3rd/4th year
                year_match = True
            
            # CGPA threshold (40% of component)
            cgpa_meets_requirement = True
            min_cgpa = 6.0  # Default minimum
            
            # Try to extract CGPA requirement from job description or qualifications
            # For now, use default minimum
            student_cgpa = student.cgpa or 0.0
            
            if student_cgpa >= min_cgpa:
                score += 4.0  # 40% of 10 = 4
            else:
                # Proportional score if below threshold
                score += (student_cgpa / min_cgpa) * 4.0
                cgpa_meets_requirement = False
            
            # Availability (20% of component)
            available = True
            # Assume students are available (can be enhanced with actual availability data)
            score += 2.0  # 20% of 10 = 2
            
            details = {
                "year_match": year_match,
                "student_year": student_year,
                "is_internship": is_internship,
                "cgpa_meets_requirement": cgpa_meets_requirement,
                "student_cgpa": float(student_cgpa) if student_cgpa else 0.0,
                "min_cgpa": min_cgpa,
                "available": available
            }
            
            return score, details
            
        except Exception as e:
            logger.error(f"Error in practical factors calculation: {str(e)}", exc_info=True)
            return 0.0, {}
    
    def generate_explanation(self, overall_score: int, component_scores: Dict) -> Dict:
        """
        Generate human-readable explanation for the match score
        
        Args:
            overall_score: Overall match score (0-100)
            component_scores: Dict with all component scores and details
            
        Returns:
            Dict with structured explanation
        """
        # Determine overall match level
        if overall_score >= 90:
            match_level = "Excellent"
        elif overall_score >= 80:
            match_level = "Very Good"
        elif overall_score >= 70:
            match_level = "Good"
        elif overall_score >= 60:
            match_level = "Fair"
        else:
            match_level = "Low"
        
        # Identify top strengths (highest percentages)
        components = [
            ("Skill Matching", component_scores["skill_matching"]["percentage"]),
            ("Experience", component_scores["experience"]["percentage"]),
            ("Cultural Fit", component_scores["cultural_fit"]["percentage"]),
            ("Growth Potential", component_scores["growth_potential"]["percentage"]),
            ("Practical Factors", component_scores["practical_factors"]["percentage"])
        ]
        
        sorted_components = sorted(components, key=lambda x: x[1], reverse=True)
        strengths = [f"{name} ({pct:.0f}%)" for name, pct in sorted_components[:3] if pct > 60]
        
        # Identify areas for improvement (lowest percentages)
        areas_for_improvement = [
            f"{name} ({pct:.0f}%)" for name, pct in sorted_components[-2:] if pct < 70
        ]
        
        # Generate recommendation
        if overall_score >= 80:
            recommendation = "Highly recommended to apply. Strong alignment with job requirements."
        elif overall_score >= 70:
            recommendation = "Good match. Consider applying and highlighting your strengths."
        elif overall_score >= 60:
            recommendation = "Fair match. Review skill gaps and consider upskilling before applying."
        else:
            recommendation = "Consider building more relevant skills before applying."
        
        return {
            "overall_match_level": match_level,
            "match_score": overall_score,
            "strengths": strengths,
            "areas_for_improvement": areas_for_improvement,
            "recommendation": recommendation
        }
    
    async def batch_calculate_matches(
        self,
        job: Job,
        students: List[Student]
    ) -> List[Tuple[str, int, Dict]]:
        """
        Calculate matches for multiple students against one job (optimized for employer view)
        
        Args:
            job: Job object
            students: List of Student objects
            
        Returns:
            List of (student_id, match_score, explanation) tuples sorted by score DESC
        """
        results = []
        
        for student in students:
            try:
                match_score, explanation = self.calculate_match_score(student, job)
                results.append((student.id, match_score, explanation))
            except Exception as e:
                logger.error(f"Error calculating match for student {student.id}: {str(e)}")
                # Continue with other students
                continue
        
        # Sort by match score descending
        results.sort(key=lambda x: x[1], reverse=True)
        
        logger.info(f"Batch calculated {len(results)} matches for job {job.id}")
        return results

