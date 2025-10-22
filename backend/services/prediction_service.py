"""
PredictionService for serving salary and placement predictions in production.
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
from config import settings
import sys

# Add ml-services to path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '..', 'ml-services'))

try:
    from models.salary_predictor import SalaryPredictor
    from models.placement_predictor import PlacementPredictor
    from pipelines.feature_engineering import FeatureEngineer
except ImportError:
    logging.warning("ML services modules not available, prediction service will be limited")
    SalaryPredictor = None
    PlacementPredictor = None
    FeatureEngineer = None


logger = logging.getLogger(__name__)


class PredictionService:
    """Service for generating salary and placement predictions"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.salary_predictor: Optional[SalaryPredictor] = None
        self.placement_predictor: Optional[PlacementPredictor] = None
        self.feature_engineer: Optional[FeatureEngineer] = None
        self.salary_model_loaded = False
        self.placement_model_loaded = False
        
        # Initialize S3 client if credentials available
        if hasattr(settings, 'AWS_ACCESS_KEY_ID') and settings.AWS_ACCESS_KEY_ID:
            try:
                self.s3_client = boto3.client(
                    's3',
                    aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                    aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                    region_name=settings.AWS_REGION if hasattr(settings, 'AWS_REGION') else 'us-east-1'
                )
            except Exception as e:
                self.s3_client = None
                self.logger.warning(f"Could not initialize S3 client: {e}")
        else:
            self.s3_client = None
            self.logger.warning("AWS credentials not available, S3 model loading disabled")
    
    async def load_salary_model(self, model_path: str = None) -> bool:
        """
        Load salary prediction model from file or S3.
        
        Args:
            model_path: Optional local path to model file
            
        Returns:
            True if model loaded successfully, False otherwise
        """
        try:
            if model_path is None:
                # Try local path from environment variable first
                local_model_path = os.getenv('SALARY_MODEL_PATH')
                if local_model_path and os.path.exists(local_model_path):
                    self.logger.info(f"Using local salary model from env var: {local_model_path}")
                    model_path = local_model_path
                else:
                    # Try well-known local paths
                    known_paths = [
                        os.path.join(os.path.dirname(os.path.dirname(__file__)), '..', 'ml-services', 'models', 'salary_predictor_latest.pkl'),
                        os.path.join(os.path.dirname(os.path.dirname(__file__)), 'models', 'salary_predictor_latest.pkl'),
                        'salary_predictor_latest.pkl',
                        'salary_predictor_v1.pkl'
                    ]
                    
                    for path in known_paths:
                        if os.path.exists(path):
                            self.logger.info(f"Found local salary model at: {path}")
                            model_path = path
                            break
                    
                    # If no local model found, try S3
                    if model_path is None:
                        if self.s3_client:
                            self.logger.info("No local salary model found, downloading from S3...")
                            bucket_name = settings.S3_BUCKET_NAME if hasattr(settings, 'S3_BUCKET_NAME') else 'o-disha-models'
                            s3_key = "models/salary_predictor_latest.pkl"
                            
                            # Download to temporary file
                            def download_from_s3():
                                with tempfile.NamedTemporaryFile(delete=False, suffix='.pkl') as tmp_file:
                                    try:
                                        self.s3_client.download_fileobj(bucket_name, s3_key, tmp_file)
                                        return tmp_file.name
                                    except Exception as e:
                                        self.logger.error(f"Failed to download from S3: {e}")
                                        return None
                            
                            model_path = await run_in_threadpool(download_from_s3)
                            if model_path is None:
                                self.logger.warning("Could not download salary model from S3")
                                return False
                        else:
                            self.logger.warning("No local salary model found and S3 client not available")
                            return False
            
            # Load model
            self.logger.info(f"Loading salary model from {model_path}...")
            
            def load_model():
                return joblib.load(model_path)
            
            model_data = await run_in_threadpool(load_model)
            
            # Initialize predictor and restore state
            if SalaryPredictor is None:
                self.logger.error("SalaryPredictor class not available")
                return False
            
            self.salary_predictor = SalaryPredictor()
            self.salary_predictor.model = model_data['model']
            self.salary_predictor.feature_names = model_data['feature_names']
            self.salary_predictor.model_metrics = model_data.get('metrics', {})
            self.salary_predictor.trained = model_data.get('trained', True)
            
            self.salary_model_loaded = True
            self.logger.info("✓ Salary model loaded successfully")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to load salary model: {e}")
            return False
    
    async def load_placement_model(self, model_path: str = None) -> bool:
        """
        Load placement probability model from file or S3.
        
        Args:
            model_path: Optional local path to model file
            
        Returns:
            True if model loaded successfully, False otherwise
        """
        try:
            if model_path is None:
                # Try local path from environment variable first
                local_model_path = os.getenv('PLACEMENT_MODEL_PATH')
                if local_model_path and os.path.exists(local_model_path):
                    self.logger.info(f"Using local placement model from env var: {local_model_path}")
                    model_path = local_model_path
                else:
                    # Try well-known local paths
                    known_paths = [
                        os.path.join(os.path.dirname(os.path.dirname(__file__)), '..', 'ml-services', 'models', 'placement_predictor_latest.pkl'),
                        os.path.join(os.path.dirname(os.path.dirname(__file__)), 'models', 'placement_predictor_latest.pkl'),
                        'placement_predictor_latest.pkl',
                        'placement_predictor_v1.pkl'
                    ]
                    
                    for path in known_paths:
                        if os.path.exists(path):
                            self.logger.info(f"Found local placement model at: {path}")
                            model_path = path
                            break
                    
                    # If no local model found, try S3
                    if model_path is None:
                        if self.s3_client:
                            self.logger.info("No local placement model found, downloading from S3...")
                            bucket_name = settings.S3_BUCKET_NAME if hasattr(settings, 'S3_BUCKET_NAME') else 'o-disha-models'
                            s3_key = "models/placement_predictor_latest.pkl"
                            
                            # Download to temporary file
                            def download_from_s3():
                                with tempfile.NamedTemporaryFile(delete=False, suffix='.pkl') as tmp_file:
                                    try:
                                        self.s3_client.download_fileobj(bucket_name, s3_key, tmp_file)
                                        return tmp_file.name
                                    except Exception as e:
                                        self.logger.error(f"Failed to download from S3: {e}")
                                        return None
                            
                            model_path = await run_in_threadpool(download_from_s3)
                            if model_path is None:
                                self.logger.warning("Could not download placement model from S3")
                                return False
                        else:
                            self.logger.warning("No local placement model found and S3 client not available")
                            return False
            
            # Load model
            self.logger.info(f"Loading placement model from {model_path}...")
            
            def load_model():
                return joblib.load(model_path)
            
            model_data = await run_in_threadpool(load_model)
            
            # Initialize predictor and restore state
            if PlacementPredictor is None:
                self.logger.error("PlacementPredictor class not available")
                return False
            
            self.placement_predictor = PlacementPredictor()
            self.placement_predictor.model = model_data['model']
            self.placement_predictor.feature_names = model_data['feature_names']
            self.placement_predictor.model_metrics = model_data.get('metrics', {})
            self.placement_predictor.trained = model_data.get('trained', True)
            self.placement_predictor.probability_threshold = model_data.get('threshold', 0.5)
            
            self.placement_model_loaded = True
            self.logger.info("✓ Placement model loaded successfully")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to load placement model: {e}")
            return False
    
    async def load_all_models(self) -> Dict[str, bool]:
        """
        Load both salary and placement models.
        
        Returns:
            Dictionary with loading status for each model
        """
        self.logger.info("Loading all prediction models...")
        
        salary_loaded = await self.load_salary_model()
        placement_loaded = await self.load_placement_model()
        
        return {
            "salary_model": salary_loaded,
            "placement_model": placement_loaded
        }
    
    def _extract_student_features(self, student: Student) -> dict:
        """
        Extract features from student profile for prediction.
        
        Args:
            student: Student instance
            
        Returns:
            Dictionary of features
        """
        # Calculate derived features
        skill_count = len(student.skills) if student.skills else 0
        avg_skill_proficiency = (
            sum(s.proficiency_level for s in student.skills) / skill_count
            if skill_count > 0 else 0
        )
        certification_count = len(student.certifications) if student.certifications else 0
        project_count = len(student.projects) if student.projects else 0
        
        # Get college tier
        college_tier = 1  # Default to basic
        if student.college:
            tier_mapping = {'basic': 1, 'professional': 2, 'enterprise': 3}
            college_tier = tier_mapping.get(student.college.subscription_tier, 1)
        
        features = {
            'cgpa': student.cgpa if student.cgpa else 0,
            'skill_count': skill_count,
            'avg_skill_proficiency': avg_skill_proficiency,
            'certification_count': certification_count,
            'project_count': project_count,
            'career_readiness_score': student.career_readiness_score if student.career_readiness_score else 0,
            'college_tier_encoded': college_tier,
            'branch': student.branch if student.branch else 'Other'
        }
        
        return features
    
    async def predict_salary(self, student: Student, include_confidence: bool = True) -> Dict:
        """
        Predict expected salary for student.
        
        Args:
            student: Student instance
            include_confidence: Whether to include confidence intervals
            
        Returns:
            Dictionary with prediction results
        """
        if not self.salary_model_loaded:
            # Try to load model
            loaded = await self.load_salary_model()
            if not loaded:
                raise ValueError("Salary model not available")
        
        # Extract features
        features = self._extract_student_features(student)
        
        # Create DataFrame with all required features
        feature_dict = {
            'cgpa': [features['cgpa']],
            'skill_count': [features['skill_count']],
            'avg_skill_proficiency': [features['avg_skill_proficiency']],
            'certification_count': [features['certification_count']],
            'project_count': [features['project_count']],
            'career_readiness_score': [features['career_readiness_score']],
            'college_tier_encoded': [features['college_tier_encoded']]
        }
        
        # Add branch encoding if model uses it
        if self.salary_predictor.feature_names:
            for feature_name in self.salary_predictor.feature_names:
                if feature_name.startswith('branch_'):
                    branch_name = feature_name.replace('branch_', '')
                    feature_dict[feature_name] = [1 if features['branch'] == branch_name else 0]
        
        X = pd.DataFrame(feature_dict)
        
        # Ensure columns match model's expected features
        for col in self.salary_predictor.feature_names:
            if col not in X.columns:
                X[col] = 0
        
        X = X[self.salary_predictor.feature_names]
        
        # Predict
        if include_confidence:
            mean_pred, lower, upper = self.salary_predictor.predict_with_confidence(X)
            
            result = {
                "predicted_salary": float(mean_pred[0]),
                "confidence_lower": float(lower[0]),
                "confidence_upper": float(upper[0]),
                "confidence_interval": f"{lower[0]:.1f}-{upper[0]:.1f} LPA"
            }
        else:
            prediction = self.salary_predictor.predict(X)
            result = {
                "predicted_salary": float(prediction[0])
            }
        
        return result
    
    async def predict_placement_probability(self, student: Student) -> Dict:
        """
        Predict placement probability for student.
        
        Args:
            student: Student instance
            
        Returns:
            Dictionary with prediction results
        """
        if not self.placement_model_loaded:
            # Try to load model
            loaded = await self.load_placement_model()
            if not loaded:
                raise ValueError("Placement model not available")
        
        # Extract features
        features = self._extract_student_features(student)
        
        # Create DataFrame with all required features
        feature_dict = {
            'cgpa': [features['cgpa']],
            'skill_count': [features['skill_count']],
            'avg_skill_proficiency': [features['avg_skill_proficiency']],
            'certification_count': [features['certification_count']],
            'project_count': [features['project_count']],
            'career_readiness_score': [features['career_readiness_score']],
            'college_tier_encoded': [features['college_tier_encoded']]
        }
        
        # Add branch encoding if model uses it
        if self.placement_predictor.feature_names:
            for feature_name in self.placement_predictor.feature_names:
                if feature_name.startswith('branch_'):
                    branch_name = feature_name.replace('branch_', '')
                    feature_dict[feature_name] = [1 if features['branch'] == branch_name else 0]
        
        X = pd.DataFrame(feature_dict)
        
        # Ensure columns match model's expected features
        for col in self.placement_predictor.feature_names:
            if col not in X.columns:
                X[col] = 0
        
        X = X[self.placement_predictor.feature_names]
        
        # Predict with confidence
        prob, confidence = self.placement_predictor.predict_with_confidence(X)
        
        probability = float(prob[0])
        confidence_score = float(confidence[0])
        
        # Determine prediction category
        if probability >= 0.7:
            prediction = "Likely"
        elif probability >= 0.5:
            prediction = "Uncertain"
        else:
            prediction = "Unlikely"
        
        result = {
            "placement_probability": probability,
            "placement_percentage": int(probability * 100),
            "confidence": confidence_score,
            "prediction": prediction
        }
        
        return result
    
    async def predict_salary_what_if(
        self,
        student: Student,
        skill_additions: List[str]
    ) -> Dict:
        """
        Predict salary increase if student adds specific skills.
        
        Args:
            student: Student instance
            skill_additions: List of skills to add
            
        Returns:
            Dictionary with what-if results
        """
        if not self.salary_model_loaded:
            loaded = await self.load_salary_model()
            if not loaded:
                raise ValueError("Salary model not available")
        
        # Get base prediction
        base_result = await self.predict_salary(student, include_confidence=False)
        base_salary = base_result["predicted_salary"]
        
        # Extract base features
        features = self._extract_student_features(student)
        
        # Create modified features (add skills)
        modified_features = features.copy()
        modified_features['skill_count'] += len(skill_additions)
        
        # Create DataFrame for modified prediction
        feature_dict = {
            'cgpa': [modified_features['cgpa']],
            'skill_count': [modified_features['skill_count']],
            'avg_skill_proficiency': [modified_features['avg_skill_proficiency']],
            'certification_count': [modified_features['certification_count']],
            'project_count': [modified_features['project_count']],
            'career_readiness_score': [modified_features['career_readiness_score']],
            'college_tier_encoded': [modified_features['college_tier_encoded']]
        }
        
        # Add branch encoding
        if self.salary_predictor.feature_names:
            for feature_name in self.salary_predictor.feature_names:
                if feature_name.startswith('branch_'):
                    branch_name = feature_name.replace('branch_', '')
                    feature_dict[feature_name] = [1 if features['branch'] == branch_name else 0]
        
        X_modified = pd.DataFrame(feature_dict)
        
        # Ensure columns match
        for col in self.salary_predictor.feature_names:
            if col not in X_modified.columns:
                X_modified[col] = 0
        
        X_modified = X_modified[self.salary_predictor.feature_names]
        
        # Predict with modified features
        new_salary = float(self.salary_predictor.predict(X_modified)[0])
        
        # Calculate increase
        increase = new_salary - base_salary
        percentage_increase = (increase / base_salary * 100) if base_salary > 0 else 0
        
        return {
            "base_salary": base_salary,
            "predicted_salary": new_salary,
            "salary_increase": increase,
            "percentage_increase": percentage_increase,
            "skills_added": skill_additions
        }

