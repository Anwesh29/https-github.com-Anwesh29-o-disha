"""
RecommendationService for serving career recommendations in production.
"""

import logging
import joblib
import boto3
import os
import tempfile
import numpy as np
import pandas as pd
from typing import List, Dict, Optional
from fastapi.concurrency import run_in_threadpool

from models.student import Student
from models.career_path import CareerPath
from config import settings
import sys

# Add ml-services to path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '..', 'ml-services'))

try:
    from models.career_recommender import CareerRecommender
    from pipelines.feature_engineering import FeatureEngineer
except ImportError:
    logging.warning("ML services modules not available, recommendation service will be limited")
    CareerRecommender = None
    FeatureEngineer = None


logger = logging.getLogger(__name__)


class RecommendationService:
    """Service for generating career recommendations"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.recommender: Optional[CareerRecommender] = None
        self.feature_engineer: Optional[FeatureEngineer] = None
        self.career_paths_cache: Dict[str, dict] = {}
        self.model_loaded = False
        self.model_version = "v1.0"
        
        # Initialize S3 client if credentials available
        if settings.AWS_ACCESS_KEY_ID and settings.AWS_SECRET_ACCESS_KEY:
            self.s3_client = boto3.client(
                's3',
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                region_name=settings.AWS_REGION
            )
        else:
            self.s3_client = None
            self.logger.warning("AWS credentials not available, S3 model loading disabled")
    
    async def load_model(self, model_path: str = None) -> bool:
        """
        Load recommendation model from file or S3.
        
        Args:
            model_path: Optional local path to model file
            
        Returns:
            True if model loaded successfully, False otherwise
        """
        try:
            if model_path is None:
                # Try to download from S3
                if self.s3_client:
                    self.logger.info("Downloading model from S3...")
                    # Use dedicated models bucket
                    models_bucket = settings.AWS_S3_MODELS_BUCKET
                    s3_key = "career_recommender_latest.pkl"
                    
                    # Download to temporary file
                    def download_from_s3():
                        with tempfile.NamedTemporaryFile(delete=False, suffix='.pkl') as tmp_file:
                            try:
                                self.s3_client.download_file(
                                    models_bucket,
                                    s3_key,
                                    tmp_file.name
                                )
                                return tmp_file.name
                            except Exception as e:
                                self.logger.error(f"Failed to download model from S3: {e}")
                                return None
                    
                    model_path = await run_in_threadpool(download_from_s3)
                    
                    if model_path is None:
                        self.logger.warning("Could not download model from S3, recommendation service unavailable")
                        return False
                else:
                    self.logger.warning("No model path provided and S3 not configured")
                    return False
            
            # Load model
            self.logger.info(f"Loading model from {model_path}...")
            
            def load_model_sync():
                model_data = joblib.load(model_path)
                return model_data
            
            model_data = await run_in_threadpool(load_model_sync)
            
            # Initialize recommender and restore state
            if CareerRecommender is not None:
                self.recommender = CareerRecommender()
                self.recommender.kmeans_model = model_data.get('kmeans')
                self.recommender.cf_model = model_data.get('cf_model')
                self.recommender.cluster_career_mapping = model_data.get('cluster_mapping', {})
                self.recommender.student_ids = model_data.get('student_ids')
                self.recommender.interaction_matrix = model_data.get('interaction_matrix')
                self.recommender.interaction_student_ids = model_data.get('interaction_student_ids')
                self.recommender.interaction_career_ids = model_data.get('interaction_career_ids')
            else:
                self.logger.error("CareerRecommender class not available")
                return False
            
            # Restore feature engineer from model data
            if FeatureEngineer is not None:
                self.feature_engineer = model_data.get('feature_engineer')
                if self.feature_engineer is None:
                    self.logger.warning("Feature engineer not found in model data, creating new one")
                    self.feature_engineer = FeatureEngineer()
                else:
                    self.logger.info("Feature engineer restored from model data")
            
            self.model_loaded = True
            self.logger.info("Recommendation model loaded successfully")
            
            # Clean up temporary file if it was created
            if model_path and 'tmp' in model_path:
                try:
                    os.unlink(model_path)
                except:
                    pass
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error loading recommendation model: {e}")
            return False
    
    async def get_recommendations(
        self,
        student: Student,
        career_paths: List[CareerPath],
        top_k: int = 3
    ) -> List[Dict]:
        """
        Generate career recommendations for a student.
        
        Args:
            student: Student model instance
            career_paths: List of active career paths
            top_k: Number of recommendations to return
            
        Returns:
            List of recommendation dictionaries
        """
        # Check if model is loaded
        if not self.model_loaded:
            self.logger.warning("Model not loaded, attempting to load...")
            loaded = await self.load_model()
            if not loaded:
                self.logger.error("Failed to load model, returning empty recommendations")
                return []
        
        try:
            # Extract student features
            student_data = self._extract_student_features(student)
            
            # Create single-row DataFrame for feature engineering
            student_df = pd.DataFrame([student_data])
            
            # For MVP, if feature engineer not fitted, we'll use raw features
            # In production, feature engineer should be saved with model
            if self.feature_engineer:
                try:
                    # Try to transform (will fail if not fitted)
                    student_features_df = self.feature_engineer.transform(student_df)
                except:
                    # If not fitted, fit on this data (not ideal for production)
                    self.logger.warning("Feature engineer not fitted, fitting on current data")
                    student_features_df = self.feature_engineer.fit_transform(student_df)
                
                student_features = student_features_df.drop('student_id', axis=1).values[0]
            else:
                # Fallback: use simplified features
                student_features = np.array([
                    student.cgpa or 0,
                    len(student.skills),
                    len(student.certifications),
                    len(student.projects)
                ])
            
            # Create career paths DataFrame
            career_paths_df = pd.DataFrame([{
                'career_path_id': cp.id,
                'name': cp.name,
                'category': cp.category,
                'required_skills': cp.required_skills or [],
                'preferred_skills': cp.preferred_skills or [],
                'min_cgpa': cp.min_cgpa or 0,
                'relevant_branches': cp.relevant_branches or [],
                'avg_salary_min': cp.avg_salary_min,
                'avg_salary_max': cp.avg_salary_max,
                'job_count_estimate': cp.job_count_estimate,
                'growth_rate': cp.growth_rate
            } for cp in career_paths])
            
            # Generate recommendations
            recommendations = self.recommender.predict_hybrid(
                student.id,
                student_features,
                student_data,
                career_paths_df,
                top_k=top_k
            )
            
            # Enrich recommendations with full career path details
            enriched_recommendations = []
            for rec in recommendations:
                career_path = next((cp for cp in career_paths if cp.id == rec['career_path_id']), None)
                if career_path:
                    enriched_rec = self._enrich_recommendation(rec, career_path, student)
                    enriched_recommendations.append(enriched_rec)
            
            return enriched_recommendations
            
        except Exception as e:
            self.logger.error(f"Error generating recommendations: {e}")
            return []
    
    def _extract_student_features(self, student: Student) -> dict:
        """
        Extract features from Student model.
        
        Args:
            student: Student model instance
            
        Returns:
            Dictionary with student features
        """
        # Calculate skill metrics
        skill_count = len(student.skills)
        avg_skill_proficiency = sum(s.proficiency_level for s in student.skills) / skill_count if skill_count > 0 else 0
        verified_skill_count = sum(1 for s in student.skills if s.is_verified)
        skills_list = ",".join([s.skill_name for s in student.skills])
        
        # Get latest CRS
        latest_crs = student.crs_history[0] if student.crs_history else None
        
        return {
            'student_id': student.id,
            'email': student.email,
            'first_name': student.first_name,
            'last_name': student.last_name,
            'branch': student.branch,
            'year': student.year,
            'cgpa': student.cgpa or 0.0,
            'college_name': student.college.name if student.college else '',
            'college_city': student.college.city if student.college else '',
            'skill_count': skill_count,
            'avg_skill_proficiency': avg_skill_proficiency,
            'verified_skill_count': verified_skill_count,
            'skills_list': skills_list,
            'certification_count': len(student.certifications),
            'project_count': len(student.projects),
            'has_github': bool(student.github_url),
            'has_linkedin': bool(student.linkedin_url),
            'has_resume': bool(student.resume_url),
            'career_readiness_score': latest_crs.score if latest_crs else 0,
            'profile_completeness': student.profile_completeness
        }
    
    def _enrich_recommendation(self, rec: dict, career_path: CareerPath, student: Student) -> dict:
        """
        Enrich recommendation with full details and explanations.
        
        Args:
            rec: Basic recommendation dictionary
            career_path: CareerPath model instance
            student: Student model instance
            
        Returns:
            Enriched recommendation dictionary
        """
        # Format salary range
        salary_range = f"₹{career_path.avg_salary_min}-{career_path.avg_salary_max} LPA" if career_path.avg_salary_min else "Not specified"
        
        # Calculate gap severity
        missing_skills_count = len(rec['explanation'].get('missing_skills', []))
        if missing_skills_count == 0:
            gap_severity = "low"
            time_to_ready = "Ready now"
        elif missing_skills_count <= 2:
            gap_severity = "low"
            time_to_ready = "1-2 months"
        elif missing_skills_count <= 4:
            gap_severity = "medium"
            time_to_ready = "2-4 months"
        else:
            gap_severity = "high"
            time_to_ready = "4-6 months"
        
        # Generate why_recommended text
        match_score = rec['match_score']
        matching_skills = rec['explanation'].get('matching_skills', [])
        
        if match_score >= 80:
            why_recommended = f"Excellent match! You have {len(matching_skills)} of the key skills required for this role."
        elif match_score >= 60:
            why_recommended = f"Good match! You have {len(matching_skills)} relevant skills and can develop the remaining ones."
        else:
            why_recommended = f"Potential match with {len(matching_skills)} relevant skills. Consider building more skills in this area."
        
        # Add cluster insight
        cluster_insight = "Based on successful students with similar profiles, this career path has high success rates."
        
        return {
            'career_path_id': career_path.id,
            'name': career_path.name,
            'category': career_path.category,
            'description': career_path.description,
            'match_score': rec['match_score'],
            'rank': rec['rank'],
            'explanation': {
                'why_recommended': why_recommended,
                'matching_skills': matching_skills,
                'skill_gaps': rec['explanation'].get('missing_skills', []),
                'gap_severity': gap_severity,
                'estimated_time_to_ready': time_to_ready,
                'cluster_insight': cluster_insight
            },
            'avg_salary_range': salary_range,
            'job_count_estimate': career_path.job_count_estimate,
            'growth_rate': career_path.growth_rate
        }
    
    def get_model_version(self) -> str:
        """Get the current model version"""
        return self.model_version

