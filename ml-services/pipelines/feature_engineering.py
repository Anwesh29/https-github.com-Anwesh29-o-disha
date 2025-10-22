"""
FeatureEngineer for transforming student data into ML features.
"""

import pandas as pd
import numpy as np
import logging
from typing import List, Dict
from sklearn.preprocessing import StandardScaler, LabelEncoder, MultiLabelBinarizer


logger = logging.getLogger(__name__)


class FeatureEngineer:
    """Transforms student data into ML features"""
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.branch_encoder = LabelEncoder()
        self.city_encoder = LabelEncoder()
        self.skill_binarizer = MultiLabelBinarizer()
        self.fitted = False
        self.feature_names = []
    
    def fit_transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Fit and transform student data into ML features.
        
        Args:
            df: DataFrame with student data
            
        Returns:
            DataFrame with engineered features
        """
        logger.info(f"Engineering features for {len(df)} students")
        
        # Create a copy to avoid modifying original
        data = df.copy()
        
        # Handle missing values
        data['cgpa'] = data['cgpa'].fillna(0.0)
        data['skill_count'] = data['skill_count'].fillna(0)
        data['avg_skill_proficiency'] = data['avg_skill_proficiency'].fillna(0.0)
        data['verified_skill_count'] = data['verified_skill_count'].fillna(0)
        data['certification_count'] = data['certification_count'].fillna(0)
        data['project_count'] = data['project_count'].fillna(0)
        data['career_readiness_score'] = data['career_readiness_score'].fillna(0)
        data['profile_completeness'] = data['profile_completeness'].fillna(0)
        data['branch'] = data['branch'].fillna('Unknown')
        data['college_city'] = data['college_city'].fillna('Unknown')
        data['skills_list'] = data['skills_list'].fillna('')
        
        # Numerical features
        numerical_features = [
            'cgpa', 'skill_count', 'avg_skill_proficiency', 'verified_skill_count',
            'certification_count', 'project_count', 'career_readiness_score', 'profile_completeness'
        ]
        
        # Fit and transform numerical features
        numerical_data = self.scaler.fit_transform(data[numerical_features])
        numerical_df = pd.DataFrame(
            numerical_data,
            columns=[f'scaled_{col}' for col in numerical_features],
            index=data.index
        )
        
        # Categorical features - Branch
        data['branch_encoded'] = self.branch_encoder.fit_transform(data['branch'])
        
        # Categorical features - College City
        data['city_encoded'] = self.city_encoder.fit_transform(data['college_city'])
        
        # Binary features
        data['has_github_int'] = data['has_github'].astype(int)
        data['has_linkedin_int'] = data['has_linkedin'].astype(int)
        data['has_resume_int'] = data['has_resume'].astype(int)
        
        # Skill features - Multi-hot encoding
        skills_lists = data['skills_list'].apply(lambda x: x.split(',') if x else [])
        skills_matrix = self.skill_binarizer.fit_transform(skills_lists)
        skills_df = pd.DataFrame(
            skills_matrix,
            columns=[f'skill_{skill}' for skill in self.skill_binarizer.classes_],
            index=data.index
        )
        
        # Combine all features
        feature_df = pd.concat([
            data[['student_id']],
            numerical_df,
            data[['branch_encoded', 'city_encoded', 'has_github_int', 'has_linkedin_int', 'has_resume_int']],
            skills_df
        ], axis=1)
        
        # Store feature names
        self.feature_names = [col for col in feature_df.columns if col != 'student_id']
        self.fitted = True
        
        logger.info(f"Generated {len(self.feature_names)} features")
        return feature_df
    
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Transform new student data using fitted transformers.
        
        Args:
            df: DataFrame with student data
            
        Returns:
            DataFrame with engineered features
        """
        if not self.fitted:
            raise ValueError("FeatureEngineer must be fitted before transform")
        
        logger.info(f"Transforming features for {len(df)} students")
        
        # Create a copy to avoid modifying original
        data = df.copy()
        
        # Handle missing values (same as fit_transform)
        data['cgpa'] = data['cgpa'].fillna(0.0)
        data['skill_count'] = data['skill_count'].fillna(0)
        data['avg_skill_proficiency'] = data['avg_skill_proficiency'].fillna(0.0)
        data['verified_skill_count'] = data['verified_skill_count'].fillna(0)
        data['certification_count'] = data['certification_count'].fillna(0)
        data['project_count'] = data['project_count'].fillna(0)
        data['career_readiness_score'] = data['career_readiness_score'].fillna(0)
        data['profile_completeness'] = data['profile_completeness'].fillna(0)
        data['branch'] = data['branch'].fillna('Unknown')
        data['college_city'] = data['college_city'].fillna('Unknown')
        data['skills_list'] = data['skills_list'].fillna('')
        
        # Numerical features
        numerical_features = [
            'cgpa', 'skill_count', 'avg_skill_proficiency', 'verified_skill_count',
            'certification_count', 'project_count', 'career_readiness_score', 'profile_completeness'
        ]
        
        # Transform numerical features
        numerical_data = self.scaler.transform(data[numerical_features])
        numerical_df = pd.DataFrame(
            numerical_data,
            columns=[f'scaled_{col}' for col in numerical_features],
            index=data.index
        )
        
        # Transform categorical features
        data['branch_encoded'] = self.branch_encoder.transform(data['branch'])
        data['city_encoded'] = self.city_encoder.transform(data['college_city'])
        
        # Binary features
        data['has_github_int'] = data['has_github'].astype(int)
        data['has_linkedin_int'] = data['has_linkedin'].astype(int)
        data['has_resume_int'] = data['has_resume'].astype(int)
        
        # Skill features
        skills_lists = data['skills_list'].apply(lambda x: x.split(',') if x else [])
        skills_matrix = self.skill_binarizer.transform(skills_lists)
        skills_df = pd.DataFrame(
            skills_matrix,
            columns=[f'skill_{skill}' for skill in self.skill_binarizer.classes_],
            index=data.index
        )
        
        # Combine all features
        feature_df = pd.concat([
            data[['student_id']],
            numerical_df,
            data[['branch_encoded', 'city_encoded', 'has_github_int', 'has_linkedin_int', 'has_resume_int']],
            skills_df
        ], axis=1)
        
        return feature_df
    
    def get_feature_names(self) -> List[str]:
        """Get list of all feature column names"""
        return self.feature_names
    
    def extract_skills_list(self, student_data: dict) -> List[str]:
        """
        Helper to extract skill names from student skills array.
        
        Args:
            student_data: Dictionary with student data including skills
            
        Returns:
            List of skill names
        """
        if 'skills' in student_data and isinstance(student_data['skills'], list):
            return [skill.get('skill_name', '') for skill in student_data['skills']]
        return []

